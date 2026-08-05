"""Classification engine module.

This module provides the classification engine contracts and interfaces
for image and video frame classification.
"""

from .contracts import (
    IClassificationEngine,
    ClassificationInput,
    ClassificationOutput,
    ClassificationConfig,
    ClassificationStarted,
    ClassificationCompleted,
    ClassificationFailed,
    ModelLoaded,
    ModelUnloaded,
    ClassificationException,
    ClassificationModelNotFoundException,
    ClassificationInputException,
    ClassificationProcessingException,
    ClassificationTimeoutException,
    ClassificationGPUException,
)
from .entities import ClassificationResult, ClassificationSession, ClassificationStatistics
from .repositories import IClassificationRepository
from .services import ClassificationServiceBase
from .controllers import IClassificationController

__all__ = [
    # Interfaces
    "IClassificationEngine",
    "IClassificationRepository",
    "IClassificationController",
    # DTOs
    "ClassificationInput",
    "ClassificationOutput",
    "ClassificationConfig",
    # Events
    "ClassificationStarted",
    "ClassificationCompleted",
    "ClassificationFailed",
    "ModelLoaded",
    "ModelUnloaded",
    # Exceptions
    "ClassificationException",
    "ClassificationModelNotFoundException",
    "ClassificationInputException",
    "ClassificationProcessingException",
    "ClassificationTimeoutException",
    "ClassificationGPUException",
    # Entities
    "ClassificationResult",
    "ClassificationSession",
    "ClassificationStatistics",
    # Services
    "ClassificationServiceBase",
]
