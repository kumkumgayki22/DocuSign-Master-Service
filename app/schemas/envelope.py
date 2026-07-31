from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class EnvelopeRecipient(BaseModel):
    """Signer / Recipient details for envelope creation."""
    recipient_id: str = Field("1", description="Unique recipient ID within envelope")
    name: str = Field(..., description="Full name of recipient")
    email: str = Field(..., description="Email address of recipient")
    role_name: Optional[str] = Field("Signer1", description="Role name in template")
    routing_order: int = Field(1, ge=1, description="Routing sequence order")


class DocumentPayload(BaseModel):
    """Document upload schema for envelope creation."""
    document_id: str = Field("1", description="Document ID within envelope")
    name: str = Field(..., description="Document file name (e.g. Contract.pdf)")
    file_extension: str = Field("pdf", description="File extension (pdf, docx)")
    document_base64: str = Field(..., description="Base64 encoded string of document file content")


class EnvelopeCreateRequest(BaseModel):
    """Request model for creating and sending an envelope."""
    subject: str = Field(..., description="Email subject line for signers")
    template_id: Optional[str] = Field(None, description="DocuSign Template ID (if creating from template)")
    documents: List[DocumentPayload] = Field(default_factory=list, description="Documents attached to envelope")
    recipients: List[EnvelopeRecipient] = Field(..., min_items=1, description="List of signers/recipients")
    status: str = Field("sent", description="Initial envelope status: 'sent' or 'created' (draft)")


class RecipientViewRequest(BaseModel):
    """Request model for generating an embedded signing Recipient View URL."""
    recipient_id: str = Field("1", description="Recipient ID")
    name: str = Field(..., description="Full name of signer")
    email: str = Field(..., description="Email address of signer")
    return_url: str = Field(..., description="Redirect URL after signing session completes")
    client_user_id: str = Field(..., description="Client application unique user identifier for embedded signing")
    authentication_method: str = Field("email", description="Authentication method description")


class RecipientViewResponse(BaseModel):
    """Recipient View URL response schema."""
    url: str = Field(..., description="DocuSign embedded signing session URL")
    expires_at: Optional[str] = Field(None, description="Expiration timestamp for signing session link")


class VoidEnvelopeRequest(BaseModel):
    """Request model for voiding an active envelope."""
    void_reason: str = Field(..., min_length=3, description="Mandatory reason for voiding the envelope")


class EnvelopeOperationResponse(BaseModel):
    """Generic envelope operation status response."""
    envelope_id: str = Field(..., description="DocuSign Envelope ID")
    status: str = Field(..., description="Resulting envelope status")
    message: str = Field("Operation executed successfully", description="Status summary message")


class EnvelopeSummary(BaseModel):
    """DocuSign envelope summary schema."""
    envelope_id: str = Field(..., description="Unique DocuSign Envelope ID")
    status: str = Field(..., description="Envelope status (e.g. sent, delivered, completed, voided)")
    subject: Optional[str] = Field(None, description="Email subject line of envelope")
    created_at: Optional[str] = Field(None, description="Creation ISO timestamp")
    sent_at: Optional[str] = Field(None, description="Sent ISO timestamp")
    completed_at: Optional[str] = Field(None, description="Completion ISO timestamp")
    status_changed_at: Optional[str] = Field(None, description="Last status change ISO timestamp")


class EnvelopeListResponse(BaseModel):
    """Paginated Envelope list response schema."""
    result_set_size: int = Field(..., description="Number of envelopes returned in current page")
    start_position: int = Field(..., description="Pagination start position offset")
    end_position: int = Field(..., description="Pagination end position offset")
    total_set_size: int = Field(..., description="Total available envelope count in query window")
    envelopes: List[EnvelopeSummary] = Field(default_factory=list, description="List of envelope summaries")


class SyncRequest(BaseModel):
    """Request model for starting envelope synchronization."""
    from_date: Optional[str] = Field(
        None, description="Optional starting ISO timestamp (e.g. 2026-01-01T00:00:00Z)"
    )
    count: int = Field(50, ge=1, le=100, description="Page size count per request batch")
    force_full_sync: bool = Field(
        False, description="If True, ignores stored checkpoint and syncs all envelopes"
    )


class SyncStatusResponse(BaseModel):
    """Synchronization state and checkpoint status response."""
    account_id: str = Field(..., description="DocuSign Account ID")
    status: str = Field(..., description="Status: idle, in_progress, completed, failed")
    last_sync_timestamp: Optional[str] = Field(None, description="ISO timestamp of last successful sync")
    total_envelopes_synced: int = Field(..., description="Total envelopes processed")
    last_start_position: int = Field(..., description="Last processed pagination offset")
    last_error: Optional[str] = Field(None, description="Error details if sync failed")
    updated_at: str = Field(..., description="ISO timestamp when status was updated")


class EnvelopeDetail(BaseModel):
    """Comprehensive single envelope details schema."""
    envelope_id: str = Field(..., description="DocuSign Envelope ID")
    status: str = Field(..., description="Envelope status")
    subject: Optional[str] = Field(None, description="Email subject")
    created_at: Optional[str] = Field(None, description="Creation timestamp")
    sent_at: Optional[str] = Field(None, description="Sent timestamp")
    completed_at: Optional[str] = Field(None, description="Completion timestamp")
    status_changed_at: Optional[str] = Field(None, description="Status change timestamp")
    raw_data: Dict[str, Any] = Field(default_factory=dict, description="Complete raw payload from DocuSign API")
