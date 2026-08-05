"""Detection engine exceptions.

This module contains exception classes for the detection engine.
"""

from .detection_exceptions import (
    DetectionException,
    DetectionModelNotFoundException,
    DetectionInputException,
    DetectionProcessingException,
    DetectionTimeoutException,
    DetectionGPUException,
)

__all__ = [
    "DetectionException",
    "DetectionModelNotFoundException",
    "DetectionInputException",
    "DetectionProcessingException",
    "DetectionTimeoutException",
    "DetectionGPUException",
]
