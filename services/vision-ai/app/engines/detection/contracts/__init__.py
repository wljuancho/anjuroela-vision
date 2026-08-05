"""Detection engine contracts.

This module contains all contracts for the detection engine,
including interfaces, DTOs, events, and exceptions.
"""

from .interfaces import IDetectionEngine
from .dto import DetectionInput, DetectionOutput, DetectionConfig
from .events import DetectionStarted, DetectionCompleted, DetectionFailed
from .exceptions import (
    DetectionException,
    DetectionModelNotFoundException,
    DetectionInputException,
    DetectionProcessingException,
    DetectionTimeoutException,
    DetectionGPUException,
)

__all__ = [
    "IDetectionEngine",
    "DetectionInput",
    "DetectionOutput",
    "DetectionConfig",
    "DetectionStarted",
    "DetectionCompleted",
    "DetectionFailed",
    "DetectionException",
    "DetectionModelNotFoundException",
    "DetectionInputException",
    "DetectionProcessingException",
    "DetectionTimeoutException",
    "DetectionGPUException",
]
