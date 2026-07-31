from typing import Dict, Optional
from app.models.sync_checkpoint import SyncCheckpoint


class CheckpointRepository:
    """Repository for reading and persisting envelope synchronization checkpoints."""

    def __init__(self) -> None:
        # In-memory storage indexed by account_id
        self._store: Dict[str, SyncCheckpoint] = {}

    def get_checkpoint(self, account_id: str) -> SyncCheckpoint:
        """Retrieves or creates initial checkpoint for a given DocuSign Account ID."""
        if account_id not in self._store:
            self._store[account_id] = SyncCheckpoint(account_id=account_id)
        return self._store[account_id]

    def save_checkpoint(self, checkpoint: SyncCheckpoint) -> None:
        """Persists updated sync checkpoint."""
        self._store[checkpoint.account_id] = checkpoint

    def reset_checkpoint(self, account_id: str) -> SyncCheckpoint:
        """Resets sync checkpoint for clean re-synchronization."""
        checkpoint = SyncCheckpoint(account_id=account_id)
        self._store[account_id] = checkpoint
        return checkpoint


# Global singleton instance
checkpoint_repository = CheckpointRepository()
