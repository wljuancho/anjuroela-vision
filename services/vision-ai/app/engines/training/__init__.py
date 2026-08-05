"""Training engine module.

This module provides interfaces, entities, services, and controllers
for model training and checkpoint management.
"""

from .contracts import (
    ITrainingEngine,
    TrainingInput,
    TrainingOutput,
    TrainingConfig,
    TrainingStarted,
    TrainingCompleted,
    EpochCompleted,
    TrainingFailed,
    CheckpointSaved,
    TrainingCancelled,
    TrainingException,
    TrainingInputException,
    TrainingProcessingException,
    TrainingConfigException,
    TrainingTimeoutException,
    TrainingJobNotFoundException,
    CheckpointException,
)
from .entities import TrainingResult, TrainingJobEntity, Checkpoint
from .repositories import ITrainingRepository
from .services import TrainingService
from .controllers import ITrainingController

__all__ = [
    # Interfaces
    "ITrainingEngine",
    "ITrainingRepository",
    "ITrainingController",
    # DTOs
    "TrainingInput",
    "TrainingOutput",
    "TrainingConfig",
    # Events
    "TrainingStarted",
    "TrainingCompleted",
    "EpochCompleted",
    "TrainingFailed",
    "CheckpointSaved",
    "TrainingCancelled",
    # Exceptions
    "TrainingException",
    "TrainingInputException",
    "TrainingProcessingException",
    "TrainingConfigException",
    "TrainingTimeoutException",
    "TrainingJobNotFoundException",
    "CheckpointException",
    # Entities
    "TrainingResult",
    "TrainingJobEntity",
    "Checkpoint",
    # Services
    "TrainingService",
]
