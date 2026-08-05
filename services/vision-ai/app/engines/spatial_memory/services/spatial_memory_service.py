"""Spatial memory engine service base class.

Base service class for spatial memory engine operations.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..contracts.interfaces.spatial_memory_engine import ISpatialMemoryEngine
from ..contracts.dto import SpatialMemoryInput, SpatialMemoryOutput, SpatialMemoryConfig
from ..repositories.spatial_memory_repository import ISpatialMemoryRepository


class SpatialMemoryServiceBase(ABC):
    """Base class for spatial memory engine services.
    
    Provides common functionality for spatial memory services and
    defines the contract for service-level operations.
    """
    
    def __init__(
        self,
        engine: ISpatialMemoryEngine,
        repository: ISpatialMemoryRepository,
    ) -> None:
        """Initialize the spatial memory service.
        
        Args:
            engine: Spatial memory engine instance
            repository: Spatial memory repository instance
        """
        self._engine = engine
        self._repository = repository
    
    @abstractmethod
    async def process_frame(
        self, 
        input_data: SpatialMemoryInput
    ) -> SpatialMemoryOutput:
        """Process frame with full lifecycle management.
        
        This method handles:
        - Input validation
        - Engine state checks
        - Result persistence
        - Statistics update
        - Event publishing
        
        Args:
            input_data: Spatial memory input
            
        Returns:
            Spatial memory output
        """
        pass
    
    @abstractmethod
    async def add_zone(self, zone: Dict[str, Any]) -> UUID:
        """Add a new zone.
        
        Args:
            zone: Zone definition
            
        Returns:
            Zone identifier
        """
        pass
    
    @abstractmethod
    async def remove_zone(self, zone_id: UUID) -> None:
        """Remove a zone.
        
        Args:
            zone_id: Zone to remove
        """
        pass
    
    @abstractmethod
    async def get_zone_occupancy(
        self, 
        zone_id: UUID
    ) -> List[Dict[str, Any]]:
        """Get objects in a zone.
        
        Args:
            zone_id: Zone identifier
            
        Returns:
            List of objects in the zone
        """
        pass
    
    @abstractmethod
    async def get_configuration(self) -> SpatialMemoryConfig:
        """Get current configuration.
        
        Returns:
            Current configuration
        """
        pass
    
    @abstractmethod
    async def update_configuration(self, config: Dict[str, Any]) -> None:
        """Update configuration.
        
        Args:
            config: Configuration updates
        """
        pass
    
    @abstractmethod
    async def get_statistics(self) -> Dict[str, Any]:
        """Get spatial memory statistics.
        
        Returns:
            Statistics dictionary
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Check if the spatial memory service is healthy.
        
        Returns:
            True if healthy, False otherwise
        """
        pass
