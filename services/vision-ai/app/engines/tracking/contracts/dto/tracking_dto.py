"""Tracking engine DTOs.

Data transfer objects for tracking engine inputs and outputs.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ....shared.dto import EngineInput, EngineOutput, DetectedObject, FrameReference


@dataclass(frozen=True)
class TrackingInput(EngineInput):
    """Input data for tracking operations.
    
    Attributes:
        frame: Reference to the frame to analyze
        detections: List of detected objects from detection engine
        previous_tracks: Previous track states for continuity
        max_distance: Maximum distance for association
    """
    
    frame: FrameReference = field(default_factory=FrameReference)
    detections: List[DetectedObject] = field(default_factory=list)
    previous_tracks: Dict[str, Any] = field(default_factory=dict)
    max_distance: float = 100.0


@dataclass(frozen=True)
class TrackingOutput(EngineOutput):
    """Output data from tracking operations.
    
    Attributes:
        tracked_objects: List of tracked objects with IDs
        new_tracks: Number of new tracks created
        lost_tracks: Number of tracks that were lost
        frame_reference: Reference to the analyzed frame
    """
    
    tracked_objects: List[TrackedObject] = field(default_factory=list)
    new_tracks: int = 0
    lost_tracks: int = 0
    frame_reference: Optional[FrameReference] = None


@dataclass(frozen=True)
class TrackedObject:
    """Represents a tracked object across frames.
    
    Attributes:
        track_id: Unique identifier for this track
        object: Current detection of the object
        age: Number of frames this track has existed
        hits: Number of successful detections
        time_since_update: Frames since last update
        velocity: Estimated velocity [dx, dy]
        trajectory: List of recent positions
    """
    
    track_id: UUID = field(default_factory=uuid4)
    object: DetectedObject = field(default_factory=DetectedObject)
    age: int = 0
    hits: int = 0
    time_since_update: int = 0
    velocity: List[float] = field(default_factory=list)
    trajectory: List[Dict[str, float]] = field(default_factory=list)


@dataclass(frozen=True)
class TrackingConfig:
    """Configuration for tracking engine.
    
    Attributes:
        max_age: Maximum frames without detection before track deletion
        min_hits: Minimum detections required to confirm track
        iou_threshold: IoU threshold for association
        max_distance: Maximum distance for association
        use_velocity: Whether to use velocity prediction
    """
    
    max_age: int = 30
    min_hits: int = 3
    iou_threshold: float = 0.3
    max_distance: float = 100.0
    use_velocity: bool = True
