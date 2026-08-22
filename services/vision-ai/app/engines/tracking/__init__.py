"""Tracking engine module.

This module provides the tracking engine contracts and interfaces
for object tracking across video frames.
"""

from .contracts import (
    ITrackingEngine,
    TrackingInput,
    TrackingOutput,
    TrackingConfig,
    TrackingStarted,
    TrackingCompleted,
    TrackCreated,
    TrackLost,
    TrackDeleted,
    TrackingException,
    TrackingInputException,
    TrackingProcessingException,
    TrackNotFoundException,
    TrackingTimeoutException,
    AssociationException,
)
from .entities import Track, TrackingSession, TrackingStatistics
from .repositories import ITrackingRepository
from .services import TrackingServiceBase
from .controllers import ITrackingController
from .headless import HeadlessTrackingEngine

__all__ = [
    # Interfaces
    "ITrackingEngine",
    "ITrackingRepository",
    "ITrackingController",
    # DTOs
    "TrackingInput",
    "TrackingOutput",
    "TrackingConfig",
    # Events
    "TrackingStarted",
    "TrackingCompleted",
    "TrackCreated",
    "TrackLost",
    "TrackDeleted",
    # Exceptions
    "TrackingException",
    "TrackingInputException",
    "TrackingProcessingException",
    "TrackNotFoundException",
    "TrackingTimeoutException",
    "AssociationException",
    # Entities
    "Track",
    "TrackingSession",
    "TrackingStatistics",
    # Services
    "TrackingServiceBase",
    "HeadlessTrackingEngine",
]
