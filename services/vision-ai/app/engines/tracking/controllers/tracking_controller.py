"""Tracking engine controller interface.

Controller interface for orchestrating tracking operations.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..contracts.dto import TrackingInput, TrackingOutput
from ..entities.tracking import TrackingSession


class ITrackingController(ABC):
    """Interface for tracking engine controllers.
    
    Controllers orchestrate tracking workflows, coordinating
    between engines, repositories, and event publishing.
    """
    
    @abstractmethod
    async def start_session(
        self, 
        source_id: str,
        config: Optional[Dict[str, Any]] = None,
    ) -> UUID:
        """Start a new tracking session.
        
        Args:
            source_id: Video source identifier
            config: Optional configuration overrides
            
        Returns:
            Session identifier
        """
        pass
    
    @abstractmethod
    async def end_session(self, session_id: UUID) -> None:
        """End a tracking session.
        
        Args:
            session_id: Session to end
        """
        pass
    
    @abstractmethod
    async def process_frame(
        self, 
        session_id: UUID,
        input_data: TrackingInput,
    ) -> TrackingOutput:
        """Process a single frame within a session.
        
        Args:
            session_id: Active session identifier
            input_data: Frame to process
            
        Returns:
            Tracking results
        """
        pass
    
    @abstractmethod
    async def get_session_status(
        self, 
        session_id: UUID
    ) -> Optional[TrackingSession]:
        """Get status of a tracking session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session information or None if not found
        """
        pass
    
    @abstractmethod
    async def get_session_results(
        self, 
        session_id: UUID
    ) -> Dict[str, Any]:
        """Get aggregated results for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Aggregated session results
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
    async def health_check(self) -> Dict[str, bool]:
        """Check health of all tracking components.
        
        Returns:
            Health status of each component
        """
        pass
