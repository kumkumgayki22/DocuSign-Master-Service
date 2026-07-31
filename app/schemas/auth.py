from typing import Optional
from pydantic import BaseModel, Field


class DocuSignTokenResponse(BaseModel):
    """DocuSign Access Token response schema."""
    access_token: str = Field(..., description="DocuSign OAuth Bearer Token")
    token_type: str = Field("Bearer", description="Token Type")
    expires_in: int = Field(..., description="Token validity in seconds (typically 3600)")
    expires_at: float = Field(..., description="UNIX timestamp when token expires")


class AuthStatusResponse(BaseModel):
    """DocuSign Authentication status summary schema."""
    is_configured: bool = Field(..., description="True if mandatory DocuSign credentials are set")
    has_valid_token: bool = Field(..., description="True if a non-expired cached token exists")
    token_expires_in_seconds: Optional[int] = Field(None, description="Remaining validity of cached token")
    account_id: Optional[str] = Field(None, description="Configured DocuSign Account ID")
    client_id: Optional[str] = Field(None, description="Configured Integration Key Client ID")
    impersonated_user_id: Optional[str] = Field(None, description="Configured Impersonated User GUID")
