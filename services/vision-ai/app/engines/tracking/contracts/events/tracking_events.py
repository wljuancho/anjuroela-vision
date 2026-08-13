"""Tracking engine events.

Events published by the tracking engine to notify about
tracking operations and results.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ....shared.events import EngineEvent, ProcessingStarted, ProcessingCompleted


@dataclass(frozen=True)
class TrackingStarted(ProcessingStarted):
    """Event published when tracking starts.
    
    Attributes:
        frame_id: Identifier of the frame being analyzed
        active_tracks: Number of active tracks before processing
    """
    
    frame_id: Optional[UUID] = None
    active_tracks: int = 0


@dataclass(frozen=True)
class TrackingCompleted(ProcessingCompleted):
    """Event published when tracking completes.
    
    Attributes:
        tracked_count: Number of objects being tracked
        new_tracks: Number of new tracks created
        lost_tracks: Number of tracks that were lost
        frame_id: Identifier of the analyzed frame
    """
    
    tracked_count: int = 0
    new_tracks: int = 0
    lost_tracks: int = 0
    frame_id: Optional[UUID] = None


@dataclass(frozen=True)
class TrackCreated(EngineEvent):
    """Event published when a new track is created.
    
    Attributes:
        track_id: Identifier of the new track
        initial_detection: Initial detection for the track
    """
    
    track_id: UUID = field(default_factory=uuid4)
    initial_detection: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class TrackLost(EngineEvent):
    """Event published when a track is lost.
    
    Attributes:
        track_id: Identifier of the lost track
        last_position: Last known position
        frames_without_detection: Frames since last detection
    """
    
    track_id: UUID = field(default_factory=uuid4)
    last_position: Dict[str, float] = field(default_factory=dict)
    frames_without_detection: int = 0


@dataclass(frozen=True)
class TrackDeleted(EngineEvent):
    """Event published when a track is deleted.
    
    Attributes:
        track_id: Identifier of the deleted track
        reason: Reason for deletion
        total_age: Total frames the track existed
    """
    
    track_id: UUID = field(default_factory=uuid4)
    reason: str = ""
    total_age: int = 0
