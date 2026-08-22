"""Spatial memory engine module.

This module provides the spatial memory engine contracts and interfaces
for maintaining spatial awareness and memory of object positions.
"""

from .contracts import (
    ISpatialMemoryEngine,
    ObjectPosition,
    SpatialMemoryInput,
    SpatialMemoryOutput,
    SpatialMemoryConfig,
    SpatialMemoryStarted,
    SpatialMemoryCompleted,
    MemoryUpdated,
    ZoneEntered,
    ZoneExited,
    ZoneCreated,
    ZoneRemoved,
    SpatialMemoryException,
    SpatialMemoryInputException,
    SpatialMemoryProcessingException,
    ZoneNotFoundException,
    ZoneDefinitionException,
    SpatialMemoryTimeoutException,
)
from .entities import SpatialObject, SpatialZone, SpatialRelationship, SpatialMemorySession
from .repositories import ISpatialMemoryRepository
from .services import SpatialMemoryServiceBase
from .controllers import ISpatialMemoryController
from .headless import HeadlessSpatialMemoryEngine, TemporalSpatialObservation

__all__ = [
    # Interfaces
    "ISpatialMemoryEngine",
    "ObjectPosition",
    "ISpatialMemoryRepository",
    "ISpatialMemoryController",
    # DTOs
    "SpatialMemoryInput",
    "SpatialMemoryOutput",
    "SpatialMemoryConfig",
    # Events
    "SpatialMemoryStarted",
    "SpatialMemoryCompleted",
    "MemoryUpdated",
    "ZoneEntered",
    "ZoneExited",
    "ZoneCreated",
    "ZoneRemoved",
    # Exceptions
    "SpatialMemoryException",
    "SpatialMemoryInputException",
    "SpatialMemoryProcessingException",
    "ZoneNotFoundException",
    "ZoneDefinitionException",
    "SpatialMemoryTimeoutException",
    # Entities
    "SpatialObject",
    "SpatialZone",
    "SpatialRelationship",
    "SpatialMemorySession",
    # Services
    "SpatialMemoryServiceBase",
    "HeadlessSpatialMemoryEngine",
    "TemporalSpatialObservation",
]
