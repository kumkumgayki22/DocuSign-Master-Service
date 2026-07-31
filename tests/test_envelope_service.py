import asyncio
import unittest
from unittest.mock import AsyncMock, patch

from app.core.config import settings
from app.schemas.envelope import (
    EnvelopeCreateRequest,
    EnvelopeRecipient,
    RecipientViewRequest,
)
from app.services.envelope_service import EnvelopeService, envelope_service


class TestEnvelopeService(unittest.TestCase):

    def setUp(self):
        self.service = EnvelopeService()
        self.mock_account_id = "test-account-id-123"

    @patch.object(envelope_service, "_execute_request", new_callable=AsyncMock)
    def test_create_envelope(self, mock_exec):
        mock_exec.return_value = {"envelopeId": "env-create-100", "status": "sent"}
        req = EnvelopeCreateRequest(
            subject="Please sign NDA",
            recipients=[EnvelopeRecipient(name="Jane Doe", email="jane@example.com")]
        )
        res = asyncio.run(envelope_service.create_envelope(req))
        self.assertEqual(res.envelope_id, "env-create-100")
        self.assertEqual(res.status, "sent")

    @patch.object(envelope_service, "_execute_request", new_callable=AsyncMock)
    def test_generate_recipient_view(self, mock_exec):
        mock_exec.return_value = {"url": "https://demo.docusign.net/Signing/mock"}
        req = RecipientViewRequest(
            name="Jane Doe",
            email="jane@example.com",
            return_url="https://myapp.com/callback",
            client_user_id="user_123"
        )
        res = asyncio.run(envelope_service.generate_recipient_view("env-100", req))
        self.assertEqual(res.url, "https://demo.docusign.net/Signing/mock")

    @patch.object(envelope_service, "_execute_request", new_callable=AsyncMock)
    def test_void_envelope(self, mock_exec):
        mock_exec.return_value = {"envelopeId": "env-100", "status": "voided"}
        res = asyncio.run(envelope_service.void_envelope("env-100", "Mistake in contract"))
        self.assertEqual(res.envelope_id, "env-100")
        self.assertEqual(res.status, "voided")

    @patch.object(settings, "DOCUSIGN_ACCOUNT_ID", "test-account-id-123")
    @patch.object(envelope_service, "_execute_with_retry", new_callable=AsyncMock)
    def test_fetch_envelopes_page(self, mock_execute):
        mock_execute.return_value = {
            "resultSetSize": "2",
            "startPosition": "0",
            "endPosition": "1",
            "totalSetSize": "2",
            "envelopes": [
                {
                    "envelopeId": "env-101",
                    "status": "completed",
                    "emailSubject": "Test Contract 1",
                    "createdDateTime": "2026-07-01T10:00:00Z"
                },
                {
                    "envelopeId": "env-102",
                    "status": "sent",
                    "emailSubject": "Test Contract 2",
                    "createdDateTime": "2026-07-02T10:00:00Z"
                }
            ]
        }

        envelopes, res_size, total_size, end_pos = asyncio.run(
            envelope_service.fetch_envelopes_page(
                account_id=self.mock_account_id,
                start_position=0,
                count=10
            )
        )

        self.assertEqual(len(envelopes), 2)
        self.assertEqual(envelopes[0].envelope_id, "env-101")
        self.assertEqual(envelopes[0].status, "completed")

    @patch.object(settings, "DOCUSIGN_ACCOUNT_ID", "test-account-id-123")
    @patch.object(envelope_service, "_execute_with_retry", new_callable=AsyncMock)
    def test_get_envelope_by_id(self, mock_execute):
        mock_execute.return_value = {
            "envelopeId": "env-999",
            "status": "completed",
            "emailSubject": "Special NDA",
            "createdDateTime": "2026-07-15T12:00:00Z"
        }

        detail = asyncio.run(envelope_service.get_envelope_by_id("env-999"))
        self.assertEqual(detail.envelope_id, "env-999")
        self.assertEqual(detail.status, "completed")
        self.assertEqual(detail.subject, "Special NDA")


if __name__ == "__main__":
    unittest.main()
