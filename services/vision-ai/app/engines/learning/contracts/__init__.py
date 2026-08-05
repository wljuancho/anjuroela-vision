"""Learning engine contracts.

This package contains all contract definitions for the learning engine.
"""

from .interfaces.learning_engine import ILearningEngine
from .dto.learning_dto import LearningInput, LearningOutput, LearningConfig
from .events.learning_events import (
    LearningStarted,
    LearningCompleted,
    ModelAdapted,
    LearningPaused,
    LearningFailed,
    EpochCompleted,
)
from .exceptions.learning_exceptions import (
    LearningException,
    LearningInputException,
    LearningProcessingException,
    LearningConfigException,
    LearningTimeoutException,
    LearningSessionNotFoundException,
    LearningRateException,
)

__all__ = [
    "ILearningEngine",
    "LearningInput",
    "LearningOutput",
    "LearningConfig",
    "LearningStarted",
    "LearningCompleted",
    "ModelAdapted",
    "LearningPaused",
    "LearningFailed",
    "EpochCompleted",
    "LearningException",
    "LearningInputException",
    "LearningProcessingException",
    "LearningConfigException",
    "LearningTimeoutException",
    "LearningSessionNotFoundException",
    "LearningRateException",
]
