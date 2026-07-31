from typing import Optional
from fastapi import APIRouter, Depends, Header, Request
from app.core.security import verify_api_key
from app.db.repositories.webhook_repository import webhook_repository
from app.schemas.webhook import WebhookIngestResponse
from app.services.webhook_service import webhook_service

router = APIRouter()


@router.post(
    "/docusign",
    response_model=WebhookIngestResponse,
    summary="Ingest DocuSign Connect Webhook Notifications"
)
async def ingest_docusign_webhook(
    request: Request,
    x_docusign_signature_1: Optional[str] = Header(None, alias="x-docusign-signature-1")
) -> WebhookIngestResponse:
    """Ingests, validates HMAC signature, deduplicates, and processes DocuSign Connect events."""
    raw_body = await request.body()
    return await webhook_service.process_webhook_payload(
        raw_body=raw_body,
        signature_header=x_docusign_signature_1
    )


@router.get(
    "/logs",
    summary="List Ingested Webhook Audit Logs"
)
async def list_webhook_logs(
    envelope_id: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    _: str = Depends(verify_api_key)
):
    """Queries logged webhook event audit records from database repository."""
    records = webhook_repository.list_webhook_logs(envelope_id=envelope_id, limit=limit, offset=offset)
    return [
        {
            "id": r.id,
            "docusign_envelope_id": r.docusign_envelope_id,
            "event_type": r.event_type,
            "signature_verified": r.signature_verified,
            "processed": r.processed,
            "received_at": r.received_at.isoformat() if r.received_at else None
        }
        for r in records
    ]
