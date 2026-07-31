import json
import unittest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.webhook import WebhookIngestResponse
from app.services.webhook_service import webhook_service

client = TestClient(app)


class TestWebhookAPI(unittest.TestCase):

    def setUp(self):
        self.payload = {
            "envelopeId": "env-webhook-test-101",
            "event": "envelope-sent"
        }
        self.raw_body = json.dumps(self.payload)

    @patch.object(webhook_service, "process_webhook_payload", new_callable=AsyncMock)
    def test_webhook_ingest_endpoint(self, mock_process):
        mock_process.return_value = WebhookIngestResponse(
            status="received",
            envelope_id="env-webhook-test-101",
            event_type="envelope-sent",
            signature_verified=True,
            processed=True,
            documents_archived=False,
            message="Webhook event processed successfully."
        )

        headers = {"x-docusign-signature-1": "test_sig_123"}
        response = client.post("/api/v1/webhooks/docusign", data=self.raw_body, headers=headers)
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "received")
        self.assertEqual(data["envelope_id"], "env-webhook-test-101")
        self.assertTrue(data["signature_verified"])


if __name__ == "__main__":
    unittest.main()
