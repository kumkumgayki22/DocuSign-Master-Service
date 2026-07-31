import time
from typing import Dict, Optional, Tuple
import jwt
import httpx
from fastapi import HTTPException, status

from app.core.config import settings
from app.core.logging import logger


class DocuSignAuthService:

    def __init__(self):
        self._access_token = None
        self._expires_at = 0.0

    def is_configured(self) -> bool:
        private_key = settings.get_docusign_private_key()

        print("CLIENT_ID:", settings.DOCUSIGN_CLIENT_ID)
        print("USER_ID:", settings.DOCUSIGN_IMPERSONATED_USER_ID)
        print("PRIVATE_KEY:", private_key is not None)

        result = bool(
            settings.DOCUSIGN_CLIENT_ID
            and settings.DOCUSIGN_IMPERSONATED_USER_ID
            and private_key
        )

        print("IS_CONFIGURED RESULT:", result)

        return result
    def has_valid_token(self) -> bool:
        """Returns True if a valid, non-expired token is currently cached in memory."""
        # 5-minute (300s) buffer before actual expiration
        return bool(self._access_token and time.time() < (self._expires_at - 300))

    def get_token_remaining_seconds(self) -> Optional[int]:
        """Returns remaining validity of cached token in seconds, if available."""
        if not self._access_token:
            return None
        remaining = int(self._expires_at - time.time())
        return max(0, remaining)

    def generate_jwt_assertion(self) -> str:
        """Generates a signed RS256 JWT assertion for DocuSign OAuth token request."""
        private_key = settings.get_docusign_private_key()
        if not private_key:
            raise ValueError("DocuSign RSA Private Key is missing or unreadable.")

        if not settings.DOCUSIGN_CLIENT_ID or not settings.DOCUSIGN_IMPERSONATED_USER_ID:
            raise ValueError("DOCUSIGN_CLIENT_ID or DOCUSIGN_IMPERSONATED_USER_ID is missing.")

        now = int(time.time())
        payload = {
            "iss": settings.DOCUSIGN_CLIENT_ID,
            "sub": settings.DOCUSIGN_IMPERSONATED_USER_ID,
            "aud": settings.DOCUSIGN_OAUTH_HOST,
            "iat": now,
            "exp": now + 3600,  # 1 hour expiration
            "scope": "signature impersonation"
        }

        headers = {
            "alg": "RS256",
            "typ": "JWT"
        }

        assertion = jwt.encode(payload, private_key, algorithm="RS256", headers=headers)
        return assertion

    async def fetch_access_token(self) -> Tuple[str, int, float]:
        """Requests a fresh OAuth access token from the DocuSign OAuth server."""
        assertion = self.generate_jwt_assertion()
        url = f"https://{settings.DOCUSIGN_OAUTH_HOST}/oauth/token"

        data = {
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": assertion
        }
        headers = {
            "Content-Type": "application/x-www-form-urlencoded"
        }

        logger.info(f"Requesting DocuSign access token from {url}...")

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, data=data, headers=headers, timeout=15.0)
            except httpx.RequestError as exc:
                logger.error(f"DocuSign OAuth network request failed: {exc}")
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=f"Failed to connect to DocuSign OAuth server: {exc}"
                )

        if response.status_code != 200:
            logger.error(f"DocuSign OAuth token error [{response.status_code}]: {response.text}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"DocuSign OAuth authentication failed: {response.text}"
            )

        token_data = response.json()
        access_token = token_data["access_token"]
        expires_in = token_data.get("expires_in", 3600)
        expires_at = time.time() + expires_in

        # Update cached token
        self._access_token = access_token
        self._expires_at = expires_at

        logger.info(f"DocuSign access token acquired successfully. Expires in {expires_in}s.")
        return access_token, expires_in, expires_at

    async def get_access_token(self, force_refresh: bool = False) -> str:
        """Retrieves cached token or fetches a fresh token if expired or forced."""
        if not force_refresh and self.has_valid_token():
            return self._access_token  # type: ignore

        if not self.is_configured():
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="DocuSign authentication credentials are not fully configured in environment."
            )

        access_token, _, _ = await self.fetch_access_token()
        return access_token

    async def get_authorization_header(self) -> Dict[str, str]:
        """Returns standard Authorization header dict for DocuSign REST API calls."""
        token = await self.get_access_token()
        return {"Authorization": f"Bearer {token}"}


# Global singleton instance
docusign_auth_service = DocuSignAuthService()
