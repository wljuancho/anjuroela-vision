"""Tracking engine contracts.

This module contains all contracts for the tracking engine,
including interfaces, DTOs, events, and exceptions.
"""

from .interfaces import ITrackingEngine
from .dto import TrackingInput, TrackingOutput, TrackingConfig
from .events import TrackingStarted, TrackingCompleted, TrackCreated, TrackLost, TrackDeleted
from .exceptions import (
    TrackingException,
    TrackingInputException,
    TrackingProcessingException,
    TrackNotFoundException,
    TrackingTimeoutException,
    AssociationException,
)

__all__ = [
    "ITrackingEngine",
    "TrackingInput",
    "TrackingOutput",
    "TrackingConfig",
    "TrackingStarted",
    "TrackingCompleted",
    "TrackCreated",
    "TrackLost",
    "TrackDeleted",
    "TrackingException",
    "TrackingInputException",
    "TrackingProcessingException",
    "TrackNotFoundException",
    "TrackingTimeoutException",
    "AssociationException",
]
