from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class TrackingStatus(str, Enum):
    """Status of a tracked object."""

    ACTIVE = "active"
    LOST = "lost"
    MERGED = "merged"
    TERMINATED = "terminated"


@dataclass
class TrajectoryPoint:
    """A point in an object's trajectory across frames."""

    frame_id: str
    sequence_number: int
    x: float
    y: float
    timestamp_seconds: float


@dataclass
class TrackingObject:
    """A tracked object persisting identity across video frames.

    Tracking objects maintain identity (external_id) across frames,
    accumulating trajectory data and status changes over time.
    """

    id: str = ""
    session_id: str = ""
    external_id: int = 0
    label: str = ""
    first_seen_frame_id: str = ""
    last_seen_frame_id: str = ""
    status: TrackingStatus = TrackingStatus.ACTIVE
    trajectory: list[TrajectoryPoint] = field(default_factory=list)

    def mark_lost(self) -> None:
        """Transition to lost status, raising a domain event."""
        from app.core.domain.patterns.events import TrackingObjectLostEvent

        self.status = TrackingStatus.LOST
        event = TrackingObjectLostEvent(
            tracking_object_id=self.id,
            session_id=self.session_id,
            external_id=self.external_id,
            last_frame_id=self.last_seen_frame_id,
        )
        # Note: events are collected by AggregateRoot, but TrackingObject
        # is not an AggregateRoot. Events should be dispatched by the
        # aggregate that owns this object (e.g., Session or PipelineContext).

    @property
    def is_active(self) -> bool:
        """Return True if the tracking object is currently active."""
        return self.status == TrackingStatus.ACTIVE

    @property
    def trajectory_length(self) -> int:
        """Return the number of points in the trajectory."""
        return len(self.trajectory)
