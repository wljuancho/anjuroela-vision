"""Tracking engine repository interface.

Repository interface for persisting tracking configuration and state.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..entities.tracking import Track, TrackingSession, TrackingStatistics


class ITrackingRepository(ABC):
    """Interface for tracking data persistence.
    
    Defines the contract for storing and retrieving tracking
    configuration, results, and statistics.
    """
    
    @abstractmethod
    async def save_configuration(
        self, 
        engine_id: str, 
        config: Dict[str, Any]
    ) -> None:
        """Save tracking engine configuration.
        
        Args:
            engine_id: Identifier of the engine instance
            config: Configuration to save
        """
        pass
    
    @abstractmethod
    async def get_configuration(
        self, 
        engine_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get tracking engine configuration.
        
        Args:
            engine_id: Identifier of the engine instance
            
        Returns:
            Configuration dictionary or None if not found
        """
        pass
    
    @abstractmethod
    async def save_track(self, track: Track) -> None:
        """Save a track.
        
        Args:
            track: Track to save
        """
        pass
    
    @abstractmethod
    async def save_tracks(self, tracks: List[Track]) -> None:
        """Save multiple tracks.
        
        Args:
            tracks: List of tracks to save
        """
        pass
    
    @abstractmethod
    async def get_track(self, track_id: UUID) -> Optional[Track]:
        """Get a track by ID.
        
        Args:
            track_id: Track identifier
            
        Returns:
            Track or None if not found
        """
        pass
    
    @abstractmethod
    async def get_active_tracks(self) -> List[Track]:
        """Get all active tracks.
        
        Returns:
            List of active tracks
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
    async def save_session(self, session: TrackingSession) -> None:
        """Save a tracking session.
        
        Args:
            session: Session to save
        """
        pass
    
    @abstractmethod
    async def get_session(self, session_id: UUID) -> Optional[TrackingSession]:
        """Get a tracking session by ID.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session or None if not found
        """
        pass
    
    @abstractmethod
    async def get_statistics(
        self, 
        engine_id: str,
        time_range: Optional[Dict[str, Any]] = None,
    ) -> TrackingStatistics:
        """Get tracking statistics.
        
        Args:
            engine_id: Engine identifier
            time_range: Optional time range filter
            
        Returns:
            Tracking statistics
        """
        pass
    
    @abstractmethod
    async def clear_old_tracks(
        self, 
        older_than_days: int
    ) -> int:
        """Clear tracks older than specified days.
        
        Args:
            older_than_days: Delete tracks older than this
            
        Returns:
            Number of tracks deleted
        """
        pass
