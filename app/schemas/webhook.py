from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class WebhookIngestResponse(BaseModel):
    """DocuSign Connect Webhook Ingestion Response Schema."""
    status: str = Field(..., description="Ingestion status: received, duplicate, ignored, error")
    envelope_id: Optional[str] = Field(None, description="DocuSign Envelope ID")
    event_type: Optional[str] = Field(None, description="DocuSign Event Type (e.g. envelope-completed)")
    signature_verified: bool = Field(..., description="True if HMAC SHA256 signature was verified")
    processed: bool = Field(..., description="True if event logic executed successfully")
    documents_archived: bool = Field(False, description="True if PDFs were fetched and stored in MinIO")
    message: Optional[str] = Field(None, description="Diagnostic info message")


class WebhookLogRecord(BaseModel):
    """Webhook Log Record model."""
    event_id: str = Field(..., description="Unique ID for webhook event")
    envelope_id: str = Field(..., description="DocuSign Envelope ID")
    event_type: str = Field(..., description="DocuSign event type")
    received_at: str = Field(..., description="ISO 8601 receipt timestamp")
    signature_verified: bool = Field(..., description="Signature verification result")
    processed: bool = Field(..., description="Processing completion status")
    raw_payload: Dict[str, Any] = Field(default_factory=dict, description="Raw event payload")
