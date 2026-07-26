from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class PipelineStatus(str, Enum):
    """Status of a pipeline execution."""

    INITIALIZED = "initialized"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


@dataclass
class PipelineContext:
    """Context object tracking the state of a pipeline execution.

    Flows through pipeline stages, accumulating state as frames
    are processed through detection and tracking.
    """

    id: str = ""
    session_id: str = ""
    current_frame_number: int = 0
    total_frames: int = 0
    status: PipelineStatus = PipelineStatus.INITIALIZED
    detections_count: int = 0
    tracking_objects_count: int = 0
    error_state: dict | None = None

    def record_frame_processed(self) -> None:
        """Mark a frame as processed, incrementing the counter."""
        self.current_frame_number += 1
        self.status = PipelineStatus.PROCESSING

    def record_detections(self, count: int) -> None:
        """Record the number of detections from a frame."""
        self.detections_count += count

    def record_tracking_objects(self, count: int) -> None:
        """Record the number of active tracking objects."""
        self.tracking_objects_count = count

    def record_error(self, error_state: dict) -> None:
        """Record a pipeline error."""
        self.status = PipelineStatus.FAILED
        self.error_state = error_state

    def complete(self) -> None:
        """Mark the pipeline as completed."""
        self.status = PipelineStatus.COMPLETED

    @property
    def progress_percentage(self) -> float:
        """Return the processing progress as a percentage."""
        if self.total_frames == 0:
            return 0.0
        return (self.current_frame_number / self.total_frames) * 100.0

    @property
    def is_finished(self) -> bool:
        """Return True if the pipeline is in a terminal state."""
        return self.status in (PipelineStatus.COMPLETED, PipelineStatus.FAILED)
