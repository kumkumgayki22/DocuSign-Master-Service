import unittest
from app.db.base import Base
from app.db.repositories.envelope_repository import envelope_repository
from app.db.repositories.webhook_repository import webhook_repository
from app.models.envelope import EnvelopeDB
from app.models.webhook_event import WebhookEventDB
from app.models.sync_checkpoint import SyncCheckpointDB


class TestDatabasePersistence(unittest.TestCase):

    def test_orm_models_metadata(self):
        """Verifies ORM model table definitions exist on Base metadata."""
        tables = Base.metadata.tables.keys()
        self.assertIn("envelopes", tables)
        self.assertIn("webhook_events", tables)
        self.assertIn("sync_checkpoints", tables)

    def test_envelope_repository_crud(self):
        """Tests EnvelopeRepository save and query operations."""
        record = envelope_repository.upsert_envelope(
            docusign_envelope_id="env-db-test-01",
            status="completed",
            subject="DB Test NDA",
            docusign_account_id="acc_123"
        )
        self.assertIsNotNone(record.id)
        self.assertEqual(record.status, "completed")

        fetched = envelope_repository.get_by_envelope_id("env-db-test-01")
        self.assertIsNotNone(fetched)
        self.assertEqual(fetched.subject, "DB Test NDA")

        records = envelope_repository.list_envelopes(status="completed")
        self.assertTrue(len(records) >= 1)

    def test_webhook_repository_crud(self):
        """Tests WebhookRepository log creation and query operations."""
        record = webhook_repository.log_webhook_event(
            event_type="envelope-sent",
            docusign_envelope_id="env-whk-db-01",
            signature_verified=True,
            processed=True
        )
        self.assertIsNotNone(record.id)
        self.assertEqual(record.event_type, "envelope-sent")

        logs = webhook_repository.list_webhook_logs(envelope_id="env-whk-db-01")
        self.assertTrue(len(logs) >= 1)


if __name__ == "__main__":
    unittest.main()
