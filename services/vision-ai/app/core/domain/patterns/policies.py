from __future__ import annotations

from typing import Protocol, runtime_checkable

from app.core.domain.entities.detection import Detection
from app.core.domain.entities.tracking_object import TrackingObject


@runtime_checkable
class DetectionPolicy(Protocol):
    """Policy protocol for filtering and validating detections.

    Implementations define rules for whether a detection should be
    accepted, filtered, or modified before persistence.
    """

    def is_satisfied(self, detection: Detection) -> bool:
        """Return True if the detection satisfies the policy rules."""
        ...


@runtime_checkable
class TrackingPolicy(Protocol):
    """Policy protocol for determining tracking behavior.

    Implementations define rules for merging, splitting, and
    marking tracking objects as lost.
    """

    def should_merge(self, detection: Detection, tracking_object: TrackingObject) -> bool:
        """Return True if the detection should be merged into the tracking object."""
        ...

    def should_create_new(self, detection: Detection) -> bool:
        """Return True if a new tracking object should be created for this detection."""
        ...

    def should_mark_lost(self, tracking_object: TrackingObject, frames_since_seen: int) -> bool:
        """Return True if the tracking object should be marked as lost."""
        ...
