from __future__ import annotations

from typing import Any, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class AnalyzeVideoRequest(BaseModel):
    """Request DTO for video analysis."""

    video_url: str = Field(description="URL of the video to analyze")
    config: Optional[dict[str, Any]] = Field(
        default=None,
        description="Optional analysis configuration overrides",
    )
    request_id: str = Field(
        default_factory=lambda: str(uuid4()),
        description="Unique request identifier",
    )


class DetectionDTO(BaseModel):
    """DTO for a detection result."""

    id: str
    frame_id: str
    label: str
    confidence: float
    bounding_box: dict[str, float]
    model_version: str = ""


class TrackingObjectDTO(BaseModel):
    """DTO for a tracking object result."""

    id: str
    external_id: int
    label: str
    status: str
    trajectory_length: int


class SessionResults(BaseModel):
    """Response DTO containing all session analysis results."""

    session_id: str
    status: str
    detections: list[DetectionDTO] = Field(default_factory=list)
    tracking_objects: list[TrackingObjectDTO] = Field(default_factory=list)
    total_frames_processed: int = 0
    processing_time_seconds: Optional[float] = None


class SessionStatusResponse(BaseModel):
    """Response DTO for session status queries."""

    session_id: str
    status: str
    progress_percentage: float = 0.0
    current_frame: int = 0
    total_frames: int = 0
    detections_count: int = 0
    tracking_objects_count: int = 0
    error_message: Optional[str] = None
