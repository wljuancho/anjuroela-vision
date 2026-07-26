from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from app.core.entities import BaseValueObject


class PixelFormat(str, Enum):
    """Pixel format of a video frame."""

    RGB = "rgb"
    BGR = "bgr"
    RGBA = "rgba"
    GRAYSCALE = "grayscale"


@dataclass(frozen=True)
class Resolution(BaseValueObject):
    """Video frame resolution in pixels."""

    width: int
    height: int

    @property
    def aspect_ratio(self) -> float:
        """Compute aspect ratio (width / height)."""
        return self.width / self.height if self.height > 0 else 0.0


@dataclass(frozen=True)
class Timestamp(BaseValueObject):
    """Temporal position within a video or session."""

    seconds: float
    frame_number: int = 0

    def __post_init__(self) -> None:
        if self.seconds < 0:
            raise ValueError("Timestamp seconds must be non-negative")


@dataclass(frozen=True)
class ConfidenceScore(BaseValueObject):
    """Detection confidence score between 0.0 and 1.0."""

    value: float

    def __post_init__(self) -> None:
        if not 0.0 <= self.value <= 1.0:
            raise ValueError("ConfidenceScore must be between 0.0 and 1.0")

    @property
    def is_high_confidence(self) -> bool:
        """Return True if confidence >= 0.7."""
        return self.value >= 0.7


@dataclass(frozen=True)
class Coordinates(BaseValueObject):
    """2D point coordinates (normalized or pixel)."""

    x: float
    y: float
