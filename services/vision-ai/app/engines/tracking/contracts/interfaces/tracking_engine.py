"""Tracking engine interface.

Defines the contract for object tracking engines that can
track objects across video frames.
"""

from abc import abstractmethod
from typing import List, Optional
from uuid import UUID

from ...shared.interfaces import IEngine
from ..contracts.dto import TrackingInput, TrackingOutput


class ITrackingEngine(IEngine[TrackingInput, TrackingOutput]):
    """Interface for object tracking engines.
    
    Tracking engines maintain object identities across frames,
    providing consistent tracking IDs and trajectory information.
    """
    
    @abstractmethod
    async def track(self, input_data: TrackingInput) -> TrackingOutput:
        """Track objects in the provided frame.
        
        Args:
            input_data: Tracking input containing frame data and previous tracks
            
        Returns:
            Tracking output with updated track positions and IDs
            
        Raises:
            TrackingException: If tracking fails
        """
        pass
    
    @abstractmethod
    async def initialize_tracks(
        self, 
        detections: List[dict]
    ) -> List[UUID]:
        """Initialize new tracks from detections.
        
        Args:
            detections: List of initial detections
            
        Returns:
            List of newly created track IDs
        """
        pass
    
    @abstractmethod
    async def get_track_history(
        self, 
        track_id: UUID
    ) -> List[dict]:
        """Get the history of a specific track.
        
        Args:
            track_id: Track identifier
            
        Returns:
            List of historical positions and states
        """
        pass
    
    @abstractmethod
    async def delete_track(self, track_id: UUID) -> None:
        """Delete a track.
        
        Args:
            track_id: Track to delete
        """
        pass
    
    @abstractmethod
    async def get_active_tracks(self) -> List[UUID]:
        """Get all active track IDs.
        
        Returns:
            List of active track identifiers
        """
        pass
    
    @abstractmethod
    async def set_max_age(self, max_age_frames: int) -> None:
        """Set maximum age for tracks before deletion.
        
        Args:
            max_age_frames: Maximum frames without detection before track deletion
        """
        pass
    
    @abstractmethod
    async def set_min_hits(self, min_hits: int) -> None:
        """Set minimum hits required to confirm a track.
        
        Args:
            min_hits: Minimum number of detections required
        """
        pass
