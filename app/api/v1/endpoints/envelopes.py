from typing import Optional
from fastapi import APIRouter, Depends, Response
from fastapi.responses import Response
from app.core.security import verify_api_key
from app.schemas.envelope import (
    EnvelopeCreateRequest,
    EnvelopeDetail,
    EnvelopeOperationResponse,
    RecipientViewRequest,
    RecipientViewResponse,
    SyncRequest,
    SyncStatusResponse,
    VoidEnvelopeRequest,
)
from app.services.envelope_service import envelope_service

router = APIRouter()


@router.post(
    "",
    response_model=EnvelopeOperationResponse,
    status_code=201,
    summary="Create and Send a New Envelope"
)
async def create_envelope(
    request: EnvelopeCreateRequest,
    _: str = Depends(verify_api_key)
) -> EnvelopeOperationResponse:
    """Creates a new envelope from uploaded documents or template and sends to recipients."""
    return await envelope_service.create_envelope(request)


@router.post(
    "/sync",
    response_model=SyncStatusResponse,
    summary="Start Envelope Synchronization"
)
async def start_envelope_sync(
    request: SyncRequest = SyncRequest(),
    _: str = Depends(verify_api_key)
) -> SyncStatusResponse:
    """Triggers pagination & incremental envelope synchronization from DocuSign."""
    return await envelope_service.sync_envelopes(
        from_date=request.from_date,
        count=request.count,
        force_full_sync=request.force_full_sync
    )


@router.get(
    "/db/list",
    summary="List Stored Envelopes from Database"
)
async def list_db_envelopes(
    status: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    _: str = Depends(verify_api_key)
):
    """Queries stored envelope records from database with optional status filter and pagination."""
    from app.db.repositories.envelope_repository import envelope_repository
    records = envelope_repository.list_envelopes(status=status, limit=limit, offset=offset)
    return [
        {
            "id": r.id,
            "docusign_envelope_id": r.docusign_envelope_id,
            "status": r.status,
            "subject": r.subject,
            "docusign_account_id": r.docusign_account_id,
            "documents_stored": r.documents_stored,
            "created_at": r.created_at.isoformat() if r.created_at else None
        }
        for r in records
    ]


@router.get(
    "/sync/status",
    response_model=SyncStatusResponse,
    summary="Get Envelope Synchronization Status"
)
async def get_envelope_sync_status() -> SyncStatusResponse:
    """Returns current synchronization status and checkpoint stats."""
    return envelope_service.get_sync_status()


@router.get(
    "/{envelope_id}",
    response_model=EnvelopeDetail,
    summary="Get Envelope Details by ID"
)
async def get_envelope_by_id(
    envelope_id: str,
    _: str = Depends(verify_api_key)
) -> EnvelopeDetail:
    """Fetches details for a specific envelope by Envelope ID."""
    return await envelope_service.get_envelope_by_id(envelope_id)


@router.post(
    "/{envelope_id}/views/recipient",
    response_model=RecipientViewResponse,
    summary="Generate Embedded Signing Recipient View URL"
)
async def generate_recipient_view(
    envelope_id: str,
    request: RecipientViewRequest,
    _: str = Depends(verify_api_key)
) -> RecipientViewResponse:
    """Generates an embedded signing Recipient View URL for in-app signing."""
    return await envelope_service.generate_recipient_view(envelope_id, request)


@router.post(
    "/{envelope_id}/void",
    response_model=EnvelopeOperationResponse,
    summary="Void an Active Envelope"
)
async def void_envelope(
    envelope_id: str,
    request: VoidEnvelopeRequest,
    _: str = Depends(verify_api_key)
) -> EnvelopeOperationResponse:
    """Voids an active in-progress envelope with a mandatory user-supplied reason."""
    return await envelope_service.void_envelope(envelope_id, request.void_reason)


@router.post(
    "/{envelope_id}/resend",
    response_model=EnvelopeOperationResponse,
    summary="Resend Envelope Reminder Notifications"
)
async def resend_envelope(
    envelope_id: str,
    _: str = Depends(verify_api_key)
) -> EnvelopeOperationResponse:
    """Triggers resending reminder notifications to pending recipients."""
    return await envelope_service.resend_envelope(envelope_id)


@router.get(
    "/{envelope_id}/documents/combined",
    summary="Download Combined Signed PDF Document"
)
async def download_combined_document(
    envelope_id: str,
    _: str = Depends(verify_api_key)
) -> Response:
    """Downloads the combined signed PDF document for an envelope."""
    pdf_bytes, filename = await envelope_service.download_envelope_document(envelope_id, "combined")
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.get(
    "/{envelope_id}/documents/certificate",
    summary="Download Certificate of Completion (CoC) PDF"
)
async def download_certificate_document(
    envelope_id: str,
    _: str = Depends(verify_api_key)
) -> Response:
    """Downloads the Certificate of Completion (CoC) PDF for an envelope."""
    pdf_bytes, filename = await envelope_service.download_envelope_document(envelope_id, "certificate")
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
