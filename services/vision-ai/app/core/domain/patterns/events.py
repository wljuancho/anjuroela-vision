from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4


@dataclass(frozen=True)
class DetectionCreatedEvent:
    """Raised when a new detection is created."""

    event_id: str = field(default_factory=lambda: str(uuid4()))
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    event_type: str = "detection.created"
    detection_id: str = ""
    frame_id: str = ""
    label: str = ""


@dataclass(frozen=True)
class DetectionReviewedEvent:
    """Raised when a detection is marked as reviewed."""

    event_id: str = field(default_factory=lambda: str(uuid4()))
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    event_type: str = "detection.reviewed"
    detection_id: str = ""
    frame_id: str = ""
    label: str = ""


@dataclass(frozen=True)
class TrackingObjectCreatedEvent:
    """Raised when a new tracking object is created."""

    event_id: str = field(default_factory=lambda: str(uuid4()))
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    event_type: str = "tracking_object.created"
    tracking_object_id: str = ""
    session_id: str = ""
    external_id: int = 0
    label: str = ""


@dataclass(frozen=True)
class TrackingObjectLostEvent:
    """Raised when a tracking object transitions to lost status."""

    event_id: str = field(default_factory=lambda: str(uuid4()))
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    event_type: str = "tracking_object.lost"
    tracking_object_id: str = ""
    session_id: str = ""
    external_id: int = 0
    last_frame_id: str = ""


@dataclass(frozen=True)
class SessionCreatedEvent:
    """Raised when a new session is created."""

    event_id: str = field(default_factory=lambda: str(uuid4()))
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    event_type: str = "session.created"
    session_id: str = ""
    source_url: str = ""


@dataclass(frozen=True)
class SessionStartedEvent:
    """Raised when a session transitions to processing."""

    event_id: str = field(default_factory=lambda: str(uuid4()))
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    event_type: str = "session.started"
    session_id: str = ""


@dataclass(frozen=True)
class SessionCompletedEvent:
    """Raised when a session completes successfully."""

    event_id: str = field(default_factory=lambda: str(uuid4()))
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    event_type: str = "session.completed"
    session_id: str = ""


@dataclass(frozen=True)
class SessionFailedEvent:
    """Raised when a session fails."""

    event_id: str = field(default_factory=lambda: str(uuid4()))
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    event_type: str = "session.failed"
    session_id: str = ""
    error_message: str = ""
