from datetime import datetime, timezone
import uuid
from typing import Any, Dict, Optional
from sqlalchemy import Boolean, Column, DateTime, JSON, String
from app.db.base import Base


class EnvelopeDB(Base):
    """SQLAlchemy model for `envelopes` database table."""
    __tablename__ = "envelopes"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    client_app_id = Column(String, nullable=True, index=True)
    docusign_envelope_id = Column(String, unique=True, nullable=False, index=True)
    template_id = Column(String, nullable=True)
    status = Column(String, nullable=False, index=True)
    subject = Column(String, nullable=True)
    recipients = Column(JSON, nullable=True)
    docusign_account_id = Column(String, nullable=True, index=True)
    documents_stored = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    def __init__(self, **kwargs):
        if "id" not in kwargs or not kwargs["id"]:
            kwargs["id"] = str(uuid.uuid4())
        super().__init__(**kwargs)
