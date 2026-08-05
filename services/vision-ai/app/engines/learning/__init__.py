"""Learning engine module.

This module provides interfaces, entities, services, and controllers
for adaptive learning and model improvement.
"""

from .contracts import (
    ILearningEngine,
    LearningInput,
    LearningOutput,
    LearningConfig,
    LearningStarted,
    LearningCompleted,
    ModelAdapted,
    LearningPaused,
    LearningFailed,
    EpochCompleted,
    LearningException,
    LearningInputException,
    LearningProcessingException,
    LearningConfigException,
    LearningTimeoutException,
    LearningSessionNotFoundException,
    LearningRateException,
)
from .entities import LearningResult, LearningSessionEntity, AdaptationResult
from .repositories import ILearningRepository
from .services import LearningService
from .controllers import ILearningController

__all__ = [
    # Interfaces
    "ILearningEngine",
    "ILearningRepository",
    "ILearningController",
    # DTOs
    "LearningInput",
    "LearningOutput",
    "LearningConfig",
    # Events
    "LearningStarted",
    "LearningCompleted",
    "ModelAdapted",
    "LearningPaused",
    "LearningFailed",
    "EpochCompleted",
    # Exceptions
    "LearningException",
    "LearningInputException",
    "LearningProcessingException",
    "LearningConfigException",
    "LearningTimeoutException",
    "LearningSessionNotFoundException",
    "LearningRateException",
    # Entities
    "LearningResult",
    "LearningSessionEntity",
    "AdaptationResult",
    # Services
    "LearningService",
]
