"""Spatial memory engine contracts.

This module contains all contracts for the spatial memory engine,
including interfaces, DTOs, events, and exceptions.
"""

from .interfaces import ISpatialMemoryEngine
from .dto import ObjectPosition, SpatialMemoryInput, SpatialMemoryOutput, SpatialMemoryConfig
from .events import (
    SpatialMemoryStarted,
    SpatialMemoryCompleted,
    MemoryUpdated,
    ZoneEntered,
    ZoneExited,
    ZoneCreated,
    ZoneRemoved,
)
from .exceptions import (
    SpatialMemoryException,
    SpatialMemoryInputException,
    SpatialMemoryProcessingException,
    ZoneNotFoundException,
    ZoneDefinitionException,
    SpatialMemoryTimeoutException,
)

__all__ = [
    "ISpatialMemoryEngine",
    "ObjectPosition",
    "SpatialMemoryInput",
    "SpatialMemoryOutput",
    "SpatialMemoryConfig",
    "SpatialMemoryStarted",
    "SpatialMemoryCompleted",
    "MemoryUpdated",
    "ZoneEntered",
    "ZoneExited",
    "ZoneCreated",
    "ZoneRemoved",
    "SpatialMemoryException",
    "SpatialMemoryInputException",
    "SpatialMemoryProcessingException",
    "ZoneNotFoundException",
    "ZoneDefinitionException",
    "SpatialMemoryTimeoutException",
]
