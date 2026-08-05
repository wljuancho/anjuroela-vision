"""Training engine contracts.

This package contains all contract definitions for the training engine.
"""

from .interfaces.training_engine import ITrainingEngine
from .dto.training_dto import TrainingInput, TrainingOutput, TrainingConfig
from .events.training_events import (
    TrainingStarted,
    TrainingCompleted,
    EpochCompleted,
    TrainingFailed,
    CheckpointSaved,
    TrainingCancelled,
)
from .exceptions.training_exceptions import (
    TrainingException,
    TrainingInputException,
    TrainingProcessingException,
    TrainingConfigException,
    TrainingTimeoutException,
    TrainingJobNotFoundException,
    CheckpointException,
)

__all__ = [
    "ITrainingEngine",
    "TrainingInput",
    "TrainingOutput",
    "TrainingConfig",
    "TrainingStarted",
    "TrainingCompleted",
    "EpochCompleted",
    "TrainingFailed",
    "CheckpointSaved",
    "TrainingCancelled",
    "TrainingException",
    "TrainingInputException",
    "TrainingProcessingException",
    "TrainingConfigException",
    "TrainingTimeoutException",
    "TrainingJobNotFoundException",
    "CheckpointException",
]
