"""Counting engine module.

This module provides the counting engine contracts and interfaces
for object counting and statistics.
"""

from .contracts import (
    ICountingEngine,
    CountingInput,
    CountingOutput,
    CountingConfig,
    CountingStarted,
    CountingCompleted,
    CountingFailed,
    ThresholdReached,
    CountingReset,
    CountingException,
    CountingInputException,
    CountingProcessingException,
    CountingCriteriaException,
    CountingThresholdException,
    CountingTimeoutException,
)
from .entities import CountingResult, CountingSession, CountingThreshold, CountingHistory
from .repositories import ICountingRepository
from .services import CountingServiceBase
from .controllers import ICountingController

__all__ = [
    # Interfaces
    "ICountingEngine",
    "ICountingRepository",
    "ICountingController",
    # DTOs
    "CountingInput",
    "CountingOutput",
    "CountingConfig",
    # Events
    "CountingStarted",
    "CountingCompleted",
    "CountingFailed",
    "ThresholdReached",
    "CountingReset",
    # Exceptions
    "CountingException",
    "CountingInputException",
    "CountingProcessingException",
    "CountingCriteriaException",
    "CountingThresholdException",
    "CountingTimeoutException",
    # Entities
    "CountingResult",
    "CountingSession",
    "CountingThreshold",
    "CountingHistory",
    # Services
    "CountingServiceBase",
]
