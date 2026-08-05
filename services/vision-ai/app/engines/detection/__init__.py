"""Detection engine module.

This module provides the detection engine contracts and interfaces
for object detection in video frames.
"""

from .contracts import (
    IDetectionEngine,
    DetectionInput,
    DetectionOutput,
    DetectionConfig,
    DetectionStarted,
    DetectionCompleted,
    DetectionFailed,
    DetectionException,
    DetectionModelNotFoundException,
    DetectionInputException,
    DetectionProcessingException,
    DetectionTimeoutException,
    DetectionGPUException,
)
from .entities import Detection, DetectionSession, DetectionStatistics
from .repositories import IDetectionRepository
from .services import DetectionServiceBase
from .controllers import IDetectionController

__all__ = [
    # Interfaces
    "IDetectionEngine",
    "IDetectionRepository",
    "IDetectionController",
    # DTOs
    "DetectionInput",
    "DetectionOutput",
    "DetectionConfig",
    # Events
    "DetectionStarted",
    "DetectionCompleted",
    "DetectionFailed",
    # Exceptions
    "DetectionException",
    "DetectionModelNotFoundException",
    "DetectionInputException",
    "DetectionProcessingException",
    "DetectionTimeoutException",
    "DetectionGPUException",
    # Entities
    "Detection",
    "DetectionSession",
    "DetectionStatistics",
    # Services
    "DetectionServiceBase",
]
