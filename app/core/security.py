from typing import Optional
from fastapi import Header, HTTPException, status
from app.core.config import settings


async def verify_api_key(
    x_api_key: Optional[str] = Header(None, alias="X-API-Key")
) -> str:
    """FastAPI dependency to validate inbound X-API-Key request headers."""
    if not settings.API_SERVICE_KEY:
        # If no service key is configured in settings, pass authentication
        return ""

    if not x_api_key or x_api_key != settings.API_SERVICE_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-API-Key authorization header.",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    return x_api_key
