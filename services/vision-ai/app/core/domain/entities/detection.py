from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.core.entities import AggregateRoot
from app.core.domain.entities.bounding_box import BoundingBox
from app.core.domain.entities.value_objects import ConfidenceScore


@dataclass
class Detection(AggregateRoot):
    """An object detection result from an inference model.

    Detections are produced by AI models analyzing video frames.
    They identify objects with a label, confidence score, and bounding box.
    """

    frame_id: str = ""
    label: str = ""
    confidence: float = 0.0
    bounding_box: BoundingBox = field(default_factory=lambda: BoundingBox(0, 0, 0, 0))
    model_version: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def confidence_score(self) -> ConfidenceScore:
        """Return the confidence as a ConfidenceScore value object."""
        return ConfidenceScore(value=self.confidence)

    def mark_reviewed(self) -> None:
        """Mark this detection as reviewed, raising a domain event."""
        from app.core.domain.patterns.events import DetectionReviewedEvent

        self.raise_event(
            DetectionReviewedEvent(
                detection_id=self.id,
                frame_id=self.frame_id,
                label=self.label,
            )
        )
