"""Spatial memory engine repository interface.

Repository interface for persisting spatial memory configuration and state.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..entities.spatial_memory import SpatialObject, SpatialZone, SpatialMemorySession


class ISpatialMemoryRepository(ABC):
    """Interface for spatial memory data persistence.
    
    Defines the contract for storing and retrieving spatial memory
    configuration, objects, zones, and session data.
    """
    
    @abstractmethod
    async def save_configuration(
        self, 
        engine_id: str, 
        config: Dict[str, Any]
    ) -> None:
        """Save spatial memory engine configuration.
        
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
        """Get spatial memory engine configuration.
        
        Args:
            engine_id: Identifier of the engine instance
            
        Returns:
            Configuration dictionary or None if not found
        """
        pass
    
    @abstractmethod
    async def save_object(self, obj: SpatialObject) -> None:
        """Save a spatial object.
        
        Args:
            obj: Object to save
        """
        pass
    
    @abstractmethod
    async def save_objects(self, objects: List[SpatialObject]) -> None:
        """Save multiple spatial objects.
        
        Args:
            objects: List of objects to save
        """
        pass
    
    @abstractmethod
    async def get_object(self, object_id: UUID) -> Optional[SpatialObject]:
        """Get a spatial object by ID.
        
        Args:
            object_id: Object identifier
            
        Returns:
            Object or None if not found
        """
        pass
    
    @abstractmethod
    async def get_all_objects(self) -> List[SpatialObject]:
        """Get all tracked objects.
        
        Returns:
            List of all tracked objects
        """
        pass
    
    @abstractmethod
    async def delete_object(self, object_id: UUID) -> None:
        """Delete a spatial object.
        
        Args:
            object_id: Object to delete
        """
        pass
    
    @abstractmethod
    async def save_zone(self, zone: SpatialZone) -> None:
        """Save a spatial zone.
        
        Args:
            zone: Zone to save
        """
        pass
    
    @abstractmethod
    async def get_zone(self, zone_id: UUID) -> Optional[SpatialZone]:
        """Get a spatial zone by ID.
        
        Args:
            zone_id: Zone identifier
            
        Returns:
            Zone or None if not found
        """
        pass
    
    @abstractmethod
    async def get_all_zones(self) -> List[SpatialZone]:
        """Get all zones.
        
        Returns:
            List of all zones
        """
        pass
    
    @abstractmethod
    async def delete_zone(self, zone_id: UUID) -> None:
        """Delete a spatial zone.
        
        Args:
            zone_id: Zone to delete
        """
        pass
    
    @abstractmethod
    async def save_session(self, session: SpatialMemorySession) -> None:
        """Save a spatial memory session.
        
        Args:
            session: Session to save
        """
        pass
    
    @abstractmethod
    async def get_session(
        self, 
        session_id: UUID
    ) -> Optional[SpatialMemorySession]:
        """Get a spatial memory session by ID.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session or None if not found
        """
        pass
    
    @abstractmethod
    async def clear_old_data(self, older_than_days: int) -> int:
        """Clear old spatial data.
        
        Args:
            older_than_days: Delete data older than this
            
        Returns:
            Number of records deleted
        """
        pass
