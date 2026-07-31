from datetime import datetime, timezone
import uuid
from typing import Optional
from pydantic import BaseModel, Field
from sqlalchemy import Column, DateTime, Integer, String, Text
from app.db.base import Base


class SyncCheckpointDB(Base):
    """SQLAlchemy model for `sync_checkpoints` database table."""
    __tablename__ = "sync_checkpoints"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    account_id = Column(String, unique=True, nullable=False, index=True)
    last_sync_timestamp = Column(String, nullable=True)
    total_envelopes_synced = Column(Integer, default=0)
    last_start_position = Column(Integer, default=0)
    status = Column(String, default="idle")
    last_error = Column(Text, nullable=True)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )


class SyncCheckpoint(BaseModel):
    """Data model tracking envelope synchronization state and checkpoint statistics."""
    account_id: str = Field(..., description="DocuSign Account ID")
    last_sync_timestamp: Optional[str] = Field(
        None, description="ISO 8601 UTC timestamp of last completed sync window"
    )
    total_envelopes_synced: int = Field(0, description="Cumulative total envelopes synced")
    last_start_position: int = Field(0, description="Last processed pagination start position")
    status: str = Field(
        "idle", description="Current status: idle, in_progress, completed, failed"
    )
    last_error: Optional[str] = Field(None, description="Error message if sync failed")
    updated_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO 8601 UTC timestamp when checkpoint was last updated"
    )

    def mark_in_progress(self) -> None:
        """Sets status to in_progress."""
        self.status = "in_progress"
        self.last_error = None
        self.updated_at = datetime.now(timezone.utc).isoformat()

    def mark_completed(self, count_added: int, sync_timestamp: str) -> None:
        """Updates checkpoint state upon successful sync completion."""
        self.status = "completed"
        self.total_envelopes_synced += count_added
        self.last_sync_timestamp = sync_timestamp
        self.last_error = None
        self.updated_at = datetime.now(timezone.utc).isoformat()

    def mark_failed(self, error_message: str) -> None:
        """Updates checkpoint state upon sync failure."""
        self.status = "failed"
        self.last_error = error_message
        self.updated_at = datetime.now(timezone.utc).isoformat()
