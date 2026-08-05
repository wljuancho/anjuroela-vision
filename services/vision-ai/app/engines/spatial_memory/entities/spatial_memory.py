"""Spatial memory engine entities.

Domain entities for the spatial memory engine.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4


@dataclass
class SpatialObject:
    """Represents an object in spatial memory.
    
    Attributes:
        object_id: Unique identifier for this object
        position: Current position [x, y, z]
        velocity: Current velocity [dx, dy, dz]
        confidence: Confidence in the position
        class_name: Object class name
        last_updated: When the position was last updated
        zones: List of zone IDs this object is in
        trajectory: List of recent positions
        metadata: Additional object metadata
    """
    
    object_id: UUID = field(default_factory=uuid4)
    position: List[float] = field(default_factory=list)
    velocity: List[float] = field(default_factory=list)
    confidence: float = 1.0
    class_name: str = ""
    last_updated: datetime = field(default_factory=datetime.utcnow)
    zones: List[UUID] = field(default_factory=list)
    trajectory: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SpatialZone:
    """Represents a zone in spatial memory.
    
    Attributes:
        zone_id: Unique identifier for this zone
        name: Human-readable zone name
        boundaries: Zone boundaries (polygon points)
        zone_type: Type of zone
        occupancy: List of object IDs currently in this zone
        created_at: When the zone was created
        metadata: Additional zone metadata
    """
    
    zone_id: UUID = field(default_factory=uuid4)
    name: str = ""
    boundaries: List[List[float]] = field(default_factory=list)
    zone_type: str = "default"
    occupancy: List[UUID] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SpatialRelationship:
    """Represents a spatial relationship between objects.
    
    Attributes:
        object_id_1: First object identifier
        object_id_2: Second object identifier
        distance: Distance between objects
        relative_position: Relative position vector
        relationship_type: Type of relationship (e.g., 'near', 'far')
        last_updated: When the relationship was last computed
    """
    
    object_id_1: UUID = field(default_factory=uuid4)
    object_id_2: UUID = field(default_factory=uuid4)
    distance: float = 0.0
    relative_position: List[float] = field(default_factory=list)
    relationship_type: str = ""
    last_updated: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SpatialMemorySession:
    """Represents a spatial memory session.
    
    Attributes:
        session_id: Unique identifier for this session
        start_time: When the session started
        end_time: When the session ended (None if ongoing)
        total_objects_tracked: Total objects tracked
        total_zones_active: Total zones active
        configuration: Configuration used
    """
    
    session_id: UUID = field(default_factory=uuid4)
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    total_objects_tracked: int = 0
    total_zones_active: int = 0
    configuration: Dict[str, Any] = field(default_factory=dict)
