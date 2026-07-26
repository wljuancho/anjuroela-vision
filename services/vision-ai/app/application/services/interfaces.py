from __future__ import annotations

from typing import Protocol, runtime_checkable

from app.core.domain.entities.detection import Detection
from app.core.domain.entities.frame import Frame
from app.core.domain.entities.session import Session
from app.core.domain.entities.tracking_object import TrackingObject
from shared.exceptions import VisionAIError
from shared.result import Result


@runtime_checkable
class VideoIngestionService(Protocol):
    """Service protocol for receiving and validating video inputs.

    Responsible for downloading video metadata, validating the source,
    and creating a session for processing.
    """

    def ingest_video(self, source_url: str, config: dict | None = None) -> Result[Session, VisionAIError]:
        """Ingest a video from a source URL and create a processing session."""
        ...


@runtime_checkable
class DetectionService(Protocol):
    """Service protocol for orchestrating detection pipelines.

    Responsible for running inference models on frames and returning
    structured detection results.
    """

    def process_frame(self, frame: Frame) -> Result[list[Detection], VisionAIError]:
        """Process a single frame through the detection pipeline."""
        ...


@runtime_checkable
class TrackingService(Protocol):
    """Service protocol for managing object tracking across frames.

    Responsible for associating detections with persistent tracking
        objects and managing the tracking lifecycle.
    """

    def process_detections(
        self,
        session_id: str,
        frame_id: str,
        detections: list[Detection],
    ) -> Result[list[TrackingObject], VisionAIError]:
        """Process detections and return updated tracking objects."""
        ...
