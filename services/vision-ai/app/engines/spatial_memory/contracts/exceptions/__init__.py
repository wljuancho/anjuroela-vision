"""Spatial memory engine exceptions.

This module contains exception classes for the spatial memory engine.
"""

from .spatial_memory_exceptions import (
    SpatialMemoryException,
    SpatialMemoryInputException,
    SpatialMemoryProcessingException,
    ZoneNotFoundException,
    ZoneDefinitionException,
    SpatialMemoryTimeoutException,
)

__all__ = [
    "SpatialMemoryException",
    "SpatialMemoryInputException",
    "SpatialMemoryProcessingException",
    "ZoneNotFoundException",
    "ZoneDefinitionException",
    "SpatialMemoryTimeoutException",
]
