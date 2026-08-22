"""Spatial memory engine DTOs.

Data transfer objects for spatial memory engine inputs and outputs.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ....shared.dto import EngineInput, EngineOutput


@dataclass(frozen=True)
class SpatialMemoryInput(EngineInput):
    """Input data for spatial memory operations.
    
    Attributes:
        objects: List of objects with positions
        timestamp: When the frame was captured
        frame_reference: Reference to the source frame
    """
    
    objects: List[ObjectPosition] = field(default_factory=list)
    frame_reference: Optional[Dict[str, Any]] = None


@dataclass(frozen=True)
class ObjectPosition:
    """Position of an object in space.
    
    Attributes:
        object_id: Unique identifier for the object
        position: Position coordinates [x, y, z]
        confidence: Confidence in the position
        velocity: Optional velocity vector
        class_name: Object class name
    """
    
    object_id: UUID = field(default_factory=uuid4)
    position: List[float] = field(default_factory=list)
    confidence: float = 1.0
    velocity: Optional[List[float]] = None
    class_name: str = ""
    zone_id: Optional[str] = None
    state: str = "OBSERVED"


@dataclass(frozen=True)
class SpatialMemoryOutput(EngineOutput):
    """Output data from spatial memory operations.
    
    Attributes:
        zone_occupancy: Map of zone IDs to objects inside
        object_zones: Map of object IDs to zones they're in
        spatial_relationships: Spatial relationships between objects
        new_entries: Objects that entered zones
        new_exits: Objects that exited zones
    """
    
    zone_occupancy: Dict[UUID, List[UUID]] = field(default_factory=dict)
    object_zones: Dict[UUID, List[UUID]] = field(default_factory=dict)
    spatial_relationships: Dict[UUID, Dict[str, Any]] = field(default_factory=dict)
    new_entries: List[Dict[str, Any]] = field(default_factory=list)
    new_exits: List[Dict[str, Any]] = field(default_factory=list)


@dataclass(frozen=True)
class ZoneDefinition:
    """Definition of a spatial zone.
    
    Attributes:
        zone_id: Unique identifier for the zone
        name: Human-readable zone name
        boundaries: Zone boundaries (polygon points)
        zone_type: Type of zone (e.g., 'entry', 'exit', 'restricted')
        metadata: Additional zone metadata
    """
    
    zone_id: UUID = field(default_factory=uuid4)
    name: str = ""
    boundaries: List[List[float]] = field(default_factory=list)
    zone_type: str = "default"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class SpatialMemoryConfig:
    """Configuration for spatial memory engine.
    
    Attributes:
        zones: List of zone definitions
        tracking_radius: Maximum distance for object association
        memory_duration: How long to remember objects (seconds)
        update_interval: Minimum time between updates
    """
    
    zones: List[ZoneDefinition] = field(default_factory=list)
    tracking_radius: float = 100.0
    memory_duration: float = 300.0
    update_interval: float = 0.1
