import base64
import hashlib
import hmac
import json
import unittest
from unittest.mock import AsyncMock, patch

from app.core.config import settings
from app.services.webhook_service import WebhookService, webhook_service


class TestWebhookService(unittest.TestCase):

    def setUp(self):
        self.secret = "test-hmac-secret-key-12345"
        self.sample_payload = {
            "envelopeId": "3b4f6a1e-89cd-4e2a-a123-9876543210ab",
            "event": "envelope-completed",
            "status": "completed"
        }
        self.raw_body = json.dumps(self.sample_payload).encode("utf-8")

    def _generate_hmac_header(self, body: bytes, secret: str) -> str:
        digest = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).digest()
        return base64.b64encode(digest).decode("utf-8")

    @patch.object(settings, "DOCUSIGN_CONNECT_HMAC_SECRET", "test-hmac-secret-key-12345")
    def test_verify_hmac_signature_valid(self):
        service = WebhookService()
        valid_header = self._generate_hmac_header(self.raw_body, "test-hmac-secret-key-12345")
        self.assertTrue(service.verify_hmac_signature(self.raw_body, valid_header))

    @patch.object(settings, "DOCUSIGN_CONNECT_HMAC_SECRET", "test-hmac-secret-key-12345")
    def test_verify_hmac_signature_invalid(self):
        service = WebhookService()
        self.assertFalse(service.verify_hmac_signature(self.raw_body, "invalid_signature_string"))

    @patch.object(settings, "DOCUSIGN_CONNECT_HMAC_SECRET", "test-hmac-secret-key-12345")
    @patch.object(webhook_service, "fetch_and_archive_documents", new_callable=AsyncMock)
    async def _run_process_webhook_test(self, mock_archive):
        mock_archive.return_value = True
        header = self._generate_hmac_header(self.raw_body, "test-hmac-secret-key-12345")
        
        response = await webhook_service.process_webhook_payload(self.raw_body, header)
        self.assertEqual(response.status, "received")
        self.assertEqual(response.envelope_id, "3b4f6a1e-89cd-4e2a-a123-9876543210ab")
        self.assertEqual(response.event_type, "envelope-completed")
        self.assertTrue(response.signature_verified)

    def test_process_webhook_payload(self):
        import asyncio
        asyncio.run(self._run_process_webhook_test())


if __name__ == "__main__":
    unittest.main()
