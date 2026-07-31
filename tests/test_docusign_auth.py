import unittest
from unittest.mock import patch, AsyncMock
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
import jwt
from fastapi.testclient import TestClient

from app.main import app
from app.core.config import settings
from app.services.docusign_auth import DocuSignAuthService, docusign_auth_service

client = TestClient(app)


def generate_mock_rsa_private_key_pem() -> str:
    """Helper to generate a temporary valid RSA 2048 private key string for testing."""
    key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    return pem.decode("utf-8")


class TestDocuSignAuthService(unittest.TestCase):

    def setUp(self):
        self.test_pem = generate_mock_rsa_private_key_pem()

    @patch.object(settings, "DOCUSIGN_CLIENT_ID", "test-client-id-123")
    @patch.object(settings, "DOCUSIGN_IMPERSONATED_USER_ID", "test-user-guid-456")
    def test_jwt_assertion_generation(self):
        with patch.object(settings, "DOCUSIGN_PRIVATE_KEY", self.test_pem):
            service = DocuSignAuthService()
            assertion = service.generate_jwt_assertion()
            self.assertIsNotNone(assertion)

            # Decode without verification to inspect claims
            decoded = jwt.decode(assertion, options={"verify_signature": False})
            self.assertEqual(decoded["iss"], "test-client-id-123")
            self.assertEqual(decoded["sub"], "test-user-guid-456")
            self.assertEqual(decoded["aud"], settings.DOCUSIGN_OAUTH_HOST)
            self.assertEqual(decoded["scope"], "signature impersonation")
            self.assertTrue("exp" in decoded)

    def test_auth_status_endpoint(self):
        response = client.get("/api/v1/auth/status")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("is_configured", data)
        self.assertIn("has_valid_token", data)

    def test_protected_token_endpoint_unauthorized(self):
        # Missing X-API-Key header should return 401
        response = client.post("/api/v1/auth/token")
        self.assertEqual(response.status_code, 401)

    @patch.object(docusign_auth_service, "get_access_token", new_callable=AsyncMock)
    @patch.object(docusign_auth_service, "get_token_remaining_seconds", return_value=3500)
    def test_protected_token_endpoint_success(self, mock_remaining, mock_get_token):
        mock_get_token.return_value = "mocked_docusign_access_token_12345"
        headers = {"X-API-Key": settings.API_SERVICE_KEY or "dev-secret-api-key-12345"}
        
        response = client.post("/api/v1/auth/token", headers=headers)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["access_token"], "mocked_docusign_access_token_12345")
        self.assertEqual(data["token_type"], "Bearer")
        self.assertEqual(data["expires_in"], 3500)


if __name__ == "__main__":
    unittest.main()
