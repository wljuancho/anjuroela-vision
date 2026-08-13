"""Spatial memory engine events.

Events published by the spatial memory engine to notify about
spatial memory operations and zone changes.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ....shared.events import EngineEvent, ProcessingStarted, ProcessingCompleted


@dataclass(frozen=True)
class SpatialMemoryStarted(ProcessingStarted):
    """Event published when spatial memory processing starts.
    
    Attributes:
        active_objects: Number of objects being tracked
        active_zones: Number of active zones
    """
    
    active_objects: int = 0
    active_zones: int = 0


@dataclass(frozen=True)
class SpatialMemoryCompleted(ProcessingCompleted):
    """Event published when spatial memory processing completes.
    
    Attributes:
        objects_tracked: Number of objects tracked
        zones_active: Number of active zones
        new_entries: Number of new zone entries
        new_exits: Number of new zone exits
    """
    
    objects_tracked: int = 0
    zones_active: int = 0
    new_entries: int = 0
    new_exits: int = 0


@dataclass(frozen=True)
class MemoryUpdated(EngineEvent):
    """Event published when spatial memory is updated.
    
    Attributes:
        objects_updated: Number of objects updated
        zones_updated: Number of zones updated
    """
    
    objects_updated: int = 0
    zones_updated: int = 0


@dataclass(frozen=True)
class ZoneEntered(EngineEvent):
    """Event published when an object enters a zone.
    
    Attributes:
        object_id: Identifier of the object
        zone_id: Identifier of the zone entered
        position: Position when entering
    """
    
    object_id: UUID = field(default_factory=uuid4)
    zone_id: UUID = field(default_factory=uuid4)
    position: List[float] = field(default_factory=list)


@dataclass(frozen=True)
class ZoneExited(EngineEvent):
    """Event published when an object exits a zone.
    
    Attributes:
        object_id: Identifier of the object
        zone_id: Identifier of the zone exited
        position: Position when exiting
        duration: Time spent in zone (seconds)
    """
    
    object_id: UUID = field(default_factory=uuid4)
    zone_id: UUID = field(default_factory=uuid4)
    position: List[float] = field(default_factory=list)
    duration: float = 0.0


@dataclass(frozen=True)
class ZoneCreated(EngineEvent):
    """Event published when a new zone is created.
    
    Attributes:
        zone_id: Identifier of the new zone
        zone_name: Name of the zone
        zone_type: Type of zone
    """
    
    zone_id: UUID = field(default_factory=uuid4)
    zone_name: str = ""
    zone_type: str = ""


@dataclass(frozen=True)
class ZoneRemoved(EngineEvent):
    """Event published when a zone is removed.
    
    Attributes:
        zone_id: Identifier of the removed zone
        zone_name: Name of the zone
    """
    
    zone_id: UUID = field(default_factory=uuid4)
    zone_name: str = ""
