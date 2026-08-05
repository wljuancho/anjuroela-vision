"""Comparison engine module.

This module provides interfaces, entities, services, and controllers
for comparison operations on images and video frames.
"""

from .contracts import (
    IComparisonEngine,
    ComparisonInput,
    ComparisonOutput,
    ComparisonConfig,
    ComparisonStarted,
    ComparisonCompleted,
    ComparisonFailed,
    SignificantChangeDetected,
    ComparisonException,
    ComparisonInputException,
    ComparisonProcessingException,
    ComparisonConfigException,
    ComparisonTimeoutException,
    ImageFormatException,
    MetricNotSupportedError,
)
from .entities import ComparisonResult, DiffRegionEntity, ComparisonSession
from .repositories import IComparisonRepository
from .services import ComparisonService
from .controllers import IComparisonController

__all__ = [
    # Interfaces
    "IComparisonEngine",
    "IComparisonRepository",
    "IComparisonController",
    # DTOs
    "ComparisonInput",
    "ComparisonOutput",
    "ComparisonConfig",
    # Events
    "ComparisonStarted",
    "ComparisonCompleted",
    "ComparisonFailed",
    "SignificantChangeDetected",
    # Exceptions
    "ComparisonException",
    "ComparisonInputException",
    "ComparisonProcessingException",
    "ComparisonConfigException",
    "ComparisonTimeoutException",
    "ImageFormatException",
    "MetricNotSupportedError",
    # Entities
    "ComparisonResult",
    "DiffRegionEntity",
    "ComparisonSession",
    # Services
    "ComparisonService",
]
