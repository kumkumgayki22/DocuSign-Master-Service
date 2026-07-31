from datetime import datetime, timezone
import uuid
from sqlalchemy import Boolean, Column, DateTime, Integer, JSON, String
from app.db.base import Base


class WebhookEventDB(Base):
    """SQLAlchemy model for `webhook_events` database table."""
    __tablename__ = "webhook_events"

    id = Column(String, primary_key=True, default=lambda: f"whk_{uuid.uuid4().hex[:12]}")
    docusign_envelope_id = Column(String, nullable=True, index=True)
    event_type = Column(String, nullable=False, index=True)
    signature_verified = Column(Boolean, default=False)
    processed = Column(Boolean, default=False)
    retry_count = Column(Integer, default=0)
    payload = Column(JSON, nullable=True)
    received_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    def __init__(self, **kwargs):
        if "id" not in kwargs or not kwargs["id"]:
            kwargs["id"] = f"whk_{uuid.uuid4().hex[:12]}"
        super().__init__(**kwargs)
