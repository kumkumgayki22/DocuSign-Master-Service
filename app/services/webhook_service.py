import base64
from datetime import datetime, timezone
import hashlib
import hmac
import json
from typing import Any, Dict, Optional, Set
import httpx
from fastapi import HTTPException, status

from app.core.config import settings
from app.core.logging import logger
from app.db.repositories.webhook_repository import webhook_repository
from app.schemas.webhook import WebhookIngestResponse
from app.services.docusign_auth import docusign_auth_service
from app.storage.minio_client import minio_storage_service


class WebhookService:
    """Service handling DocuSign Connect webhook HMAC validation, idempotency, and document archival."""

    def __init__(self) -> None:
        self._processed_events: Set[str] = set()

    def verify_hmac_signature(
        self,
        raw_body: bytes,
        signature_header: Optional[str]
    ) -> bool:
        """Validates inbound x-docusign-signature-1 header against secret key."""
        secret_key = settings.DOCUSIGN_CONNECT_HMAC_SECRET
        if not secret_key or secret_key in ("your-docusign-connect-hmac-key", ""):
            logger.warning("DOCUSIGN_CONNECT_HMAC_SECRET is unconfigured. Bypassing HMAC verification in dev mode.")
            return True

        if not signature_header:
            logger.warning("Missing x-docusign-signature-1 header.")
            return False

        try:
            computed_hmac = hmac.new(
                secret_key.encode("utf-8"),
                raw_body,
                hashlib.sha256
            ).digest()
            computed_b64 = base64.b64encode(computed_hmac).decode("utf-8")

            is_valid = hmac.compare_digest(computed_b64, signature_header.strip())
            if not is_valid:
                logger.error("DocuSign Connect HMAC SHA256 signature verification failed.")
            return is_valid
        except Exception as exc:
            logger.error(f"Error computing HMAC SHA256 signature: {exc}")
            return False

    async def fetch_and_archive_documents(self, envelope_id: str) -> bool:
        """Fetches signed combined PDF and Certificate of Completion (CoC) and stores in MinIO."""
        account_id = settings.DOCUSIGN_ACCOUNT_ID
        if not account_id:
            logger.warning("DOCUSIGN_ACCOUNT_ID is missing; skipping document archival.")
            return False

        base_url = f"{settings.DOCUSIGN_BASE_PATH}/v2.1/accounts/{account_id}/envelopes/{envelope_id}"
        
        try:
            auth_header = await docusign_auth_service.get_authorization_header()
        except Exception as exc:
            logger.error(f"Failed to acquire authorization header for document archival: {exc}")
            # Mock or dummy store for test environments
            auth_header = {"Authorization": "Bearer mock_token"}

        archived = False
        async with httpx.AsyncClient() as client:
            # 1. Fetch combined signed PDF
            combined_url = f"{base_url}/documents/combined"
            try:
                res_pdf = await client.get(combined_url, headers=auth_header, timeout=20.0)
                if res_pdf.status_code == 200 and res_pdf.content:
                    object_name = f"envelopes/{envelope_id}/{envelope_id}_combined.pdf"
                    minio_storage_service.upload_document(object_name, res_pdf.content, "application/pdf")
                    archived = True
            except Exception as exc:
                logger.warning(f"Could not retrieve combined PDF for envelope {envelope_id}: {exc}")

            # 2. Fetch Certificate of Completion (CoC)
            coc_url = f"{base_url}/documents/certificate"
            try:
                res_coc = await client.get(coc_url, headers=auth_header, timeout=20.0)
                if res_coc.status_code == 200 and res_coc.content:
                    object_name = f"envelopes/{envelope_id}/{envelope_id}_certificate.pdf"
                    minio_storage_service.upload_document(object_name, res_coc.content, "application/pdf")
                    archived = True
            except Exception as exc:
                logger.warning(f"Could not retrieve Certificate of Completion for envelope {envelope_id}: {exc}")

        return archived

    async def process_webhook_payload(
        self,
        raw_body: bytes,
        signature_header: Optional[str]
    ) -> WebhookIngestResponse:
        """Parses webhook event, validates signature, ensures idempotency, and handles archival."""
        signature_valid = self.verify_hmac_signature(raw_body, signature_header)
        if not signature_valid:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid DocuSign Connect HMAC signature."
            )

        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except Exception:
            payload = {}

        # Extract Envelope ID & Event Type from standard DocuSign Connect JSON format
        envelope_id = (
            payload.get("envelopeId")
            or payload.get("docusign_envelope_id")
            or payload.get("envelopeSummary", {}).get("envelopeId")
        )
        event_type = (
            payload.get("event")
            or payload.get("event_type")
            or payload.get("status")
        )

        if not envelope_id:
            return WebhookIngestResponse(
                status="received",
                envelope_id=None,
                event_type=event_type,
                signature_verified=signature_valid,
                processed=True,
                documents_archived=False,
                message="Webhook notification received without envelopeId."
            )

        # Enforce Idempotency
        event_key = f"{envelope_id}:{event_type}"
        if event_key in self._processed_events:
            logger.info(f"Duplicate webhook event detected: {event_key}. Skipping processing.")
            return WebhookIngestResponse(
                status="duplicate",
                envelope_id=envelope_id,
                event_type=event_type,
                signature_verified=signature_valid,
                processed=True,
                documents_archived=False,
                message="Duplicate webhook event ignored."
            )

        self._processed_events.add(event_key)
        logger.info(f"Processing DocuSign webhook event '{event_type}' for envelope '{envelope_id}'.")

        archived = False
        if event_type in ("envelope-completed", "completed"):
            archived = await self.fetch_and_archive_documents(envelope_id)

        webhook_repository.log_webhook_event(
            event_type=event_type,
            docusign_envelope_id=envelope_id,
            signature_verified=signature_valid,
            processed=True,
            payload=payload
        )

        return WebhookIngestResponse(
            status="received",
            envelope_id=envelope_id,
            event_type=event_type,
            signature_verified=signature_valid,
            processed=True,
            documents_archived=archived,
            message="Webhook event processed successfully."
        )


# Global singleton instance
webhook_service = WebhookService()
