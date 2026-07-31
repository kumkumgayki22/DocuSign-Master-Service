from typing import Dict, List, Optional
from app.models.webhook_event import WebhookEventDB


class WebhookRepository:
    """Repository for storing and querying Webhook event audit logs."""

    def __init__(self) -> None:
        self._memory_logs: List[WebhookEventDB] = []

    def log_webhook_event(
        self,
        event_type: str,
        docusign_envelope_id: Optional[str] = None,
        signature_verified: bool = False,
        processed: bool = False,
        payload: Optional[Dict] = None
    ) -> WebhookEventDB:
        """Logs an inbound webhook event audit record."""
        record = WebhookEventDB(
            docusign_envelope_id=docusign_envelope_id,
            event_type=event_type,
            signature_verified=signature_verified,
            processed=processed,
            payload=payload or {}
        )
        self._memory_logs.append(record)
        return record

    def list_webhook_logs(
        self,
        envelope_id: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[WebhookEventDB]:
        """Queries logged webhook event audit records."""
        records = self._memory_logs
        if envelope_id:
            records = [r for r in records if r.docusign_envelope_id == envelope_id]
        return records[offset : offset + limit]


webhook_repository = WebhookRepository()
