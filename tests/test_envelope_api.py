import unittest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

from app.main import app
from app.core.config import settings
from app.schemas.envelope import (
    EnvelopeDetail,
    EnvelopeOperationResponse,
    RecipientViewResponse,
    SyncStatusResponse,
)
from app.services.envelope_service import envelope_service

client = TestClient(app)


class TestEnvelopeAPI(unittest.TestCase):

    def setUp(self):
        self.headers = {"X-API-Key": settings.API_SERVICE_KEY or "dev-secret-api-key-12345"}

    def test_sync_status_endpoint(self):
        response = client.get("/api/v1/envelopes/sync/status")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("status", data)

    def test_unauthorized_access(self):
        self.assertEqual(client.post("/api/v1/envelopes/sync").status_code, 401)
        self.assertEqual(client.post("/api/v1/envelopes").status_code, 401)
        self.assertEqual(client.post("/api/v1/envelopes/env-100/void").status_code, 401)

    @patch.object(envelope_service, "create_envelope", new_callable=AsyncMock)
    def test_create_envelope_api(self, mock_create):
        mock_create.return_value = EnvelopeOperationResponse(
            envelope_id="env-new-123",
            status="sent",
            message="Envelope created successfully."
        )
        payload = {
            "subject": "Sign Contract",
            "recipients": [{"name": "John Doe", "email": "john@example.com"}]
        }
        response = client.post("/api/v1/envelopes", json=payload, headers=self.headers)
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["envelope_id"], "env-new-123")

    @patch.object(envelope_service, "generate_recipient_view", new_callable=AsyncMock)
    def test_recipient_view_api(self, mock_view):
        mock_view.return_value = RecipientViewResponse(url="https://demo.docusign.net/Signing/test")
        payload = {
            "name": "John Doe",
            "email": "john@example.com",
            "return_url": "https://example.com/return",
            "client_user_id": "usr_99"
        }
        response = client.post("/api/v1/envelopes/env-100/views/recipient", json=payload, headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["url"], "https://demo.docusign.net/Signing/test")

    @patch.object(envelope_service, "void_envelope", new_callable=AsyncMock)
    def test_void_envelope_api(self, mock_void):
        mock_void.return_value = EnvelopeOperationResponse(
            envelope_id="env-100",
            status="voided",
            message="Envelope voided"
        )
        payload = {"void_reason": "Contract terms changed"}
        response = client.post("/api/v1/envelopes/env-100/void", json=payload, headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "voided")

    @patch.object(envelope_service, "download_envelope_document", new_callable=AsyncMock)
    def test_download_combined_document(self, mock_download):
        mock_download.return_value = (b"%PDF-1.4 Mock PDF Content", "env-100_combined.pdf")
        response = client.get("/api/v1/envelopes/env-100/documents/combined", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["content-type"], "application/pdf")
        self.assertTrue(b"%PDF-1.4" in response.content)


if __name__ == "__main__":
    unittest.main()
