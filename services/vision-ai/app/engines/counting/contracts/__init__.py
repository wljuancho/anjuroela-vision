"""Counting engine contracts.

This module contains all contracts for the counting engine,
including interfaces, DTOs, events, and exceptions.
"""

from .interfaces import ICountingEngine
from .dto import CountingInput, CountingOutput, CountingConfig
from .events import (
    CountingStarted,
    CountingCompleted,
    CountingFailed,
    ThresholdReached,
    CountingReset,
)
from .exceptions import (
    CountingException,
    CountingInputException,
    CountingProcessingException,
    CountingCriteriaException,
    CountingThresholdException,
    CountingTimeoutException,
)

__all__ = [
    "ICountingEngine",
    "CountingInput",
    "CountingOutput",
    "CountingConfig",
    "CountingStarted",
    "CountingCompleted",
    "CountingFailed",
    "ThresholdReached",
    "CountingReset",
    "CountingException",
    "CountingInputException",
    "CountingProcessingException",
    "CountingCriteriaException",
    "CountingThresholdException",
    "CountingTimeoutException",
]
