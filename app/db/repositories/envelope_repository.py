from typing import Dict, List, Optional
from app.models.envelope import EnvelopeDB


class EnvelopeRepository:
    """Repository for CRUD operations on Envelope records."""

    def __init__(self) -> None:
        self._memory_store: Dict[str, EnvelopeDB] = {}

    def upsert_envelope(
        self,
        docusign_envelope_id: str,
        status: str,
        subject: Optional[str] = None,
        recipients: Optional[List[Dict]] = None,
        template_id: Optional[str] = None,
        docusign_account_id: Optional[str] = None,
        documents_stored: bool = False
    ) -> EnvelopeDB:
        """Saves or updates an envelope record."""
        if docusign_envelope_id in self._memory_store:
            record = self._memory_store[docusign_envelope_id]
            record.status = status
            if subject:
                record.subject = subject
            if recipients:
                record.recipients = recipients
            if documents_stored:
                record.documents_stored = documents_stored
        else:
            record = EnvelopeDB(
                docusign_envelope_id=docusign_envelope_id,
                status=status,
                subject=subject,
                recipients=recipients or [],
                template_id=template_id,
                docusign_account_id=docusign_account_id,
                documents_stored=documents_stored
            )
            self._memory_store[docusign_envelope_id] = record
        return record

    def get_by_envelope_id(self, docusign_envelope_id: str) -> Optional[EnvelopeDB]:
        """Retrieves envelope record by DocuSign envelope ID."""
        return self._memory_store.get(docusign_envelope_id)

    def list_envelopes(
        self,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[EnvelopeDB]:
        """Queries stored envelope records with optional status filter and pagination."""
        records = list(self._memory_store.values())
        if status:
            records = [r for r in records if r.status.lower() == status.lower()]
        return records[offset : offset + limit]


envelope_repository = EnvelopeRepository()
