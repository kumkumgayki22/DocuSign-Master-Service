from fastapi import APIRouter, Depends
from app.core.config import settings
from app.core.security import verify_api_key
from app.schemas.auth import AuthStatusResponse, DocuSignTokenResponse
from app.services.docusign_auth import docusign_auth_service

router = APIRouter()


@router.get(
    "/status",
    response_model=AuthStatusResponse,
    summary="Get DocuSign Authentication Status"
)
async def get_auth_status() -> AuthStatusResponse:
    """Returns diagnostic authentication configuration and token state."""
    return AuthStatusResponse(
        is_configured=docusign_auth_service.is_configured(),
        has_valid_token=docusign_auth_service.has_valid_token(),
        token_expires_in_seconds=docusign_auth_service.get_token_remaining_seconds(),
        account_id=settings.DOCUSIGN_ACCOUNT_ID,
        client_id=settings.DOCUSIGN_CLIENT_ID,
        impersonated_user_id=settings.DOCUSIGN_IMPERSONATED_USER_ID,
    )


@router.post(
    "/token",
    response_model=DocuSignTokenResponse,
    summary="Fetch or Refresh DocuSign Access Token"
)
async def get_or_refresh_token(
    force_refresh: bool = False,
    _: str = Depends(verify_api_key)
) -> DocuSignTokenResponse:
    """Fetches a valid cached or fresh DocuSign OAuth token. Protected by X-API-Key."""
    access_token = await docusign_auth_service.get_access_token(force_refresh=force_refresh)
    remaining_seconds = docusign_auth_service.get_token_remaining_seconds() or 3600
    expires_at = docusign_auth_service._expires_at

    return DocuSignTokenResponse(
        access_token=access_token,
        token_type="Bearer",
        expires_in=remaining_seconds,
        expires_at=expires_at
    )
