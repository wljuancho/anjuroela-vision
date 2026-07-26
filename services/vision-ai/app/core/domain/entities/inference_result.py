from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.core.entities import BaseValueObject


@dataclass(frozen=True)
class InferenceResult(BaseValueObject):
    """Result from an AI model inference pass.

    Contains the model's output metadata and references to the
    detections it produced. Does not contain detection data directly —
    detection entities are persisted separately.
    """

    model_name: str = ""
    model_version: str = ""
    detection_ids: list[str] = field(default_factory=list)
    processing_time_ms: float = 0.0
    raw_output_reference: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def detection_count(self) -> int:
        """Return the number of detections produced."""
        return len(self.detection_ids)
