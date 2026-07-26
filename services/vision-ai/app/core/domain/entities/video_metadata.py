from __future__ import annotations

from dataclasses import dataclass

from app.core.entities import BaseValueObject
from app.core.domain.entities.value_objects import Resolution


@dataclass(frozen=True)
class VideoMetadata(BaseValueObject):
    """Metadata describing a video source file.

    Captures the technical properties of the video needed for
    processing configuration and quality assessment.
    """

    source_url: str = ""
    duration_seconds: float = 0.0
    fps: float = 0.0
    width: int = 0
    height: int = 0
    codec: str = ""
    file_size_bytes: int = 0

    @property
    def resolution(self) -> Resolution:
        """Return the video resolution as a Resolution value object."""
        return Resolution(width=self.width, height=self.height)

    @property
    def total_frames(self) -> int:
        """Estimate total frames from duration and fps."""
        return int(self.duration_seconds * self.fps) if self.fps > 0 else 0
