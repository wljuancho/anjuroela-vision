"""Spatial memory engine interface.

Defines the contract for spatial memory engines that can
maintain spatial awareness and memory of object positions.
"""

from abc import abstractmethod
from typing import Dict, List, Optional
from uuid import UUID

from ...shared.interfaces import IEngine
from ..contracts.dto import SpatialMemoryInput, SpatialMemoryOutput


class ISpatialMemoryEngine(IEngine[SpatialMemoryInput, SpatialMemoryOutput]):
    """Interface for spatial memory engines.
    
    Spatial memory engines maintain awareness of object positions
    in space, track zone occupancy, and provide spatial relationships.
    """
    
    @abstractmethod
    async def process_frame(self, input_data: SpatialMemoryInput) -> SpatialMemoryOutput:
        """Process frame data and update spatial memory.
        
        Args:
            input_data: Input containing objects with positions
            
        Returns:
            Spatial memory output with relationships and zone info
            
        Raises:
            SpatialMemoryException: If processing fails
        """
        pass
    
    @abstractmethod
    async def add_zone(self, zone: Dict[str, Any]) -> UUID:
        """Add a new zone to the spatial memory.
        
        Args:
            zone: Zone definition with boundaries
            
        Returns:
            Zone identifier
        """
        pass
    
    @abstractmethod
    async def remove_zone(self, zone_id: UUID) -> None:
        """Remove a zone from the spatial memory.
        
        Args:
            zone_id: Zone to remove
        """
        pass
    
    @abstractmethod
    async def get_zone_occupancy(
        self, 
        zone_id: UUID
    ) -> List[Dict[str, Any]]:
        """Get objects currently in a zone.
        
        Args:
            zone_id: Zone identifier
            
        Returns:
            List of objects in the zone
        """
        pass
    
    @abstractmethod
    async def get_object_zones(
        self, 
        object_id: UUID
    ) -> List[UUID]:
        """Get zones containing a specific object.
        
        Args:
            object_id: Object identifier
            
        Returns:
            List of zone identifiers
        """
        pass
    
    @abstractmethod
    async def get_spatial_relationships(
        self, 
        object_id: UUID
    ) -> Dict[str, Any]:
        """Get spatial relationships for an object.
        
        Args:
            object_id: Object identifier
            
        Returns:
            Dictionary of spatial relationships
        """
        pass
    
    @abstractmethod
    async def clear_memory(self) -> None:
        """Clear all spatial memory.
        
        Resets all tracked objects and zones.
        """
        pass
