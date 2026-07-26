from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class SessionStatus(str, Enum):
    """Status of a video processing session."""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class Session:
    """A video processing session aggregating all analysis results.

    Sessions are the top-level aggregate for a video analysis request.
    They track the lifecycle from ingestion through processing to completion.
    """

    id: str = ""
    video_metadata: Any = None  # VideoMetadata value object
    status: SessionStatus = SessionStatus.PENDING
    config: dict[str, Any] = field(default_factory=dict)
    started_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime | None = None
    error_message: str | None = None

    def start(self) -> None:
        """Transition to processing status."""
        from app.core.domain.patterns.events import SessionStartedEvent

        self.status = SessionStatus.PROCESSING
        self.started_at = datetime.now(timezone.utc)
        # Event would be raised by the aggregate root if Session extended it

    def complete(self) -> None:
        """Transition to completed status."""
        from app.core.domain.patterns.events import SessionCompletedEvent

        self.status = SessionStatus.COMPLETED
        self.completed_at = datetime.now(timezone.utc)

    def fail(self, error_message: str) -> None:
        """Transition to failed status."""
        from app.core.domain.patterns.events import SessionFailedEvent

        self.status = SessionStatus.FAILED
        self.error_message = error_message

    @property
    def is_active(self) -> bool:
        """Return True if the session is in an active state."""
        return self.status in (SessionStatus.PENDING, SessionStatus.PROCESSING)

    @property
    def duration_seconds(self) -> float | None:
        """Return the processing duration if completed, else None."""
        if self.completed_at and self.started_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None
