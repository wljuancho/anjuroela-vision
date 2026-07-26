from __future__ import annotations

from dataclasses import dataclass, field

from app.core.entities import BaseEntity
from app.core.domain.entities.value_objects import PixelFormat, Resolution


@dataclass
class Frame(BaseEntity):
    """A single video frame within a processing session.

    Frames are the atomic unit of video processing. Each frame belongs to a session
    and has a sequence number indicating its position in the video.
    """

    session_id: str = ""
    sequence_number: int = 0
    timestamp_seconds: float = 0.0
    width: int = 0
    height: int = 0
    pixel_format: PixelFormat = PixelFormat.RGB
    data_reference: str = ""

    @property
    def resolution(self) -> Resolution:
        """Return the frame resolution as a Resolution value object."""
        return Resolution(width=self.width, height=self.height)
