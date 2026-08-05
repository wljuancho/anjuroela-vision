"""Tracking engine entities.

Domain entities for the tracking engine.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ...shared.dto import DetectedObject


@dataclass
class Track:
    """Represents a tracked object across frames.
    
    Attributes:
        track_id: Unique identifier for this track
        current_detection: Current detection of the object
        age: Number of frames this track has existed
        hits: Number of successful detections
        time_since_update: Frames since last update
        velocity: Estimated velocity [dx, dy]
        trajectory: List of historical positions
        created_at: When the track was created
        last_updated: When the track was last updated
        metadata: Additional track metadata
    """
    
    track_id: UUID = field(default_factory=uuid4)
    current_detection: DetectedObject = field(default_factory=DetectedObject)
    age: int = 0
    hits: int = 0
    time_since_update: int = 0
    velocity: List[float] = field(default_factory=list)
    trajectory: List[Dict[str, float]] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_updated: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TrackingSession:
    """Represents a tracking session across multiple frames.
    
    Attributes:
        session_id: Unique identifier for this session
        source_id: Video source identifier
        start_time: When the session started
        end_time: When the session ended (None if ongoing)
        total_frames: Total frames processed
        total_tracks: Total tracks created
        active_tracks: Currently active tracks
        configuration: Tracking configuration used
    """
    
    session_id: UUID = field(default_factory=uuid4)
    source_id: str = ""
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    total_frames: int = 0
    total_tracks: int = 0
    active_tracks: int = 0
    configuration: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TrackingStatistics:
    """Statistics for tracking operations.
    
    Attributes:
        average_tracks_per_frame: Average tracks per frame
        average_track_length: Average frames per track
        track_turnover_rate: Rate of track creation/deletion
        processing_time_ms: Average processing time in milliseconds
        total_frames_processed: Total frames processed
    """
    
    average_tracks_per_frame: float = 0.0
    average_track_length: float = 0.0
    track_turnover_rate: float = 0.0
    processing_time_ms: float = 0.0
    total_frames_processed: int = 0
