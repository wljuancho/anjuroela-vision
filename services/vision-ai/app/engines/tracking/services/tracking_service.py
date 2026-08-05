"""Tracking engine service base class.

Base service class for tracking engine operations.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..contracts.interfaces.tracking_engine import ITrackingEngine
from ..contracts.dto import TrackingInput, TrackingOutput, TrackingConfig
from ..repositories.tracking_repository import ITrackingRepository


class TrackingServiceBase(ABC):
    """Base class for tracking engine services.
    
    Provides common functionality for tracking services and
    defines the contract for service-level operations.
    """
    
    def __init__(
        self,
        engine: ITrackingEngine,
        repository: ITrackingRepository,
    ) -> None:
        """Initialize the tracking service.
        
        Args:
            engine: Tracking engine instance
            repository: Tracking repository instance
        """
        self._engine = engine
        self._repository = repository
    
    @abstractmethod
    async def track(self, input_data: TrackingInput) -> TrackingOutput:
        """Perform tracking with full lifecycle management.
        
        This method handles:
        - Input validation
        - Engine state checks
        - Result persistence
        - Statistics update
        - Event publishing
        
        Args:
            input_data: Tracking input
            
        Returns:
            Tracking output
        """
        pass
    
    @abstractmethod
    async def get_track_history(
        self, 
        track_id: UUID
    ) -> List[Dict[str, Any]]:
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
    async def get_configuration(self) -> TrackingConfig:
        """Get current tracking configuration.
        
        Returns:
            Current configuration
        """
        pass
    
    @abstractmethod
    async def update_configuration(self, config: Dict[str, Any]) -> None:
        """Update tracking configuration.
        
        Args:
            config: Configuration updates
        """
        pass
    
    @abstractmethod
    async def get_statistics(self) -> Dict[str, Any]:
        """Get tracking statistics.
        
        Returns:
            Statistics dictionary
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Check if the tracking service is healthy.
        
        Returns:
            True if healthy, False otherwise
        """
        pass
