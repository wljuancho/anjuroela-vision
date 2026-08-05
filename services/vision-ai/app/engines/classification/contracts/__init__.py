"""Classification engine contracts.

This module contains all contracts for the classification engine,
including interfaces, DTOs, events, and exceptions.
"""

from .interfaces import IClassificationEngine
from .dto import ClassificationInput, ClassificationOutput, ClassificationConfig
from .events import (
    ClassificationStarted,
    ClassificationCompleted,
    ClassificationFailed,
    ModelLoaded,
    ModelUnloaded,
)
from .exceptions import (
    ClassificationException,
    ClassificationModelNotFoundException,
    ClassificationInputException,
    ClassificationProcessingException,
    ClassificationTimeoutException,
    ClassificationGPUException,
)

__all__ = [
    "IClassificationEngine",
    "ClassificationInput",
    "ClassificationOutput",
    "ClassificationConfig",
    "ClassificationStarted",
    "ClassificationCompleted",
    "ClassificationFailed",
    "ModelLoaded",
    "ModelUnloaded",
    "ClassificationException",
    "ClassificationModelNotFoundException",
    "ClassificationInputException",
    "ClassificationProcessingException",
    "ClassificationTimeoutException",
    "ClassificationGPUException",
]
