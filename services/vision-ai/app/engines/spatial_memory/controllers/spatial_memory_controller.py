"""Spatial memory engine controller interface.

Controller interface for orchestrating spatial memory operations.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..contracts.dto import SpatialMemoryInput, SpatialMemoryOutput
from ..entities.spatial_memory import SpatialMemorySession


class ISpatialMemoryController(ABC):
    """Interface for spatial memory engine controllers.
    
    Controllers orchestrate spatial memory workflows, coordinating
    between engines, repositories, and event publishing.
    """
    
    @abstractmethod
    async def start_session(
        self, 
        config: Optional[Dict[str, Any]] = None,
    ) -> UUID:
        """Start a new spatial memory session.
        
        Args:
            config: Optional configuration overrides
            
        Returns:
            Session identifier
        """
        pass
    
    @abstractmethod
    async def end_session(self, session_id: UUID) -> None:
        """End a spatial memory session.
        
        Args:
            session_id: Session to end
        """
        pass
    
    @abstractmethod
    async def process_frame(
        self, 
        session_id: UUID,
        input_data: SpatialMemoryInput,
    ) -> SpatialMemoryOutput:
        """Process a frame within a session.
        
        Args:
            session_id: Active session identifier
            input_data: Frame to process
            
        Returns:
            Spatial memory results
        """
        pass
    
    @abstractmethod
    async def add_zone(
        self, 
        session_id: UUID,
        zone: Dict[str, Any],
    ) -> UUID:
        """Add a zone within a session.
        
        Args:
            session_id: Active session identifier
            zone: Zone definition
            
        Returns:
            Zone identifier
        """
        pass
    
    @abstractmethod
    async def remove_zone(
        self, 
        session_id: UUID,
        zone_id: UUID,
    ) -> None:
        """Remove a zone within a session.
        
        Args:
            session_id: Active session identifier
            zone_id: Zone to remove
        """
        pass
    
    @abstractmethod
    async def get_session_status(
        self, 
        session_id: UUID
    ) -> Optional[SpatialMemorySession]:
        """Get status of a spatial memory session.
        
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
    async def health_check(self) -> Dict[str, bool]:
        """Check health of all spatial memory components.
        
        Returns:
            Health status of each component
        """
        pass
