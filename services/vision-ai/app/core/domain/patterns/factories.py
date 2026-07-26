from __future__ import annotations

from typing import Optional, Protocol, runtime_checkable

from app.core.domain.entities.bounding_box import BoundingBox
from app.core.domain.entities.detection import Detection
from app.core.domain.entities.frame import Frame
from app.core.domain.entities.session import Session
from app.core.domain.entities.video_metadata import VideoMetadata


@runtime_checkable
class FrameFactory(Protocol):
    """Factory protocol for creating Frame entities."""

    def create(
        self,
        session_id: str,
        sequence_number: int,
        data_reference: str,
        width: int,
        height: int,
        timestamp_seconds: float = 0.0,
    ) -> Frame:
        """Create a new Frame entity with the provided attributes."""
        ...


@runtime_checkable
class DetectionFactory(Protocol):
    """Factory protocol for creating Detection entities."""

    def create(
        self,
        frame_id: str,
        label: str,
        confidence: float,
        bounding_box: BoundingBox,
        model_version: str = "",
    ) -> Detection:
        """Create a new Detection entity from inference output."""
        ...


@runtime_checkable
class SessionFactory(Protocol):
    """Factory protocol for creating Session entities."""

    def create(
        self,
        video_metadata: VideoMetadata,
        config: Optional[dict] = None,
    ) -> Session:
        """Create a new Session entity with initial configuration."""
        ...
