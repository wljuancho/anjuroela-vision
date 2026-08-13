"""Training engine DTOs.

Data transfer objects for training engine inputs and outputs.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ....shared.dto import EngineInput, EngineOutput


@dataclass(frozen=True)
class TrainingInput(EngineInput):
    """Input data for training operations.
    
    Attributes:
        dataset_path: Path to training dataset
        model_architecture: Model architecture to train
        hyperparameters: Training hyperparameters
        epochs: Number of epochs to train
        batch_size: Batch size for training
        learning_rate: Learning rate
        checkpoint_path: Optional path to resume from checkpoint
        validation_dataset_path: Optional validation dataset path
    """
    
    dataset_path: str = ""
    model_architecture: str = ""
    hyperparameters: Dict[str, Any] = field(default_factory=dict)
    epochs: int = 10
    batch_size: int = 32
    learning_rate: float = 0.001
    checkpoint_path: Optional[str] = None
    validation_dataset_path: Optional[str] = None


@dataclass(frozen=True)
class TrainingOutput(EngineOutput):
    """Output data from training operations.
    
    Attributes:
        job_id: Training job identifier
        model_id: Trained model identifier
        metrics: Training metrics
        epochs_completed: Number of epochs completed
        checkpoint_path: Path to the best checkpoint
        training_time_seconds: Total training time
        status: Training status (completed, failed, cancelled)
    """
    
    job_id: str = ""
    model_id: str = ""
    metrics: Dict[str, float] = field(default_factory=dict)
    epochs_completed: int = 0
    checkpoint_path: str = ""
    training_time_seconds: float = 0.0
    status: str = "completed"


@dataclass(frozen=True)
class TrainingJob:
    """Represents a training job.
    
    Attributes:
        id: Unique identifier for this job
        model_architecture: Model architecture being trained
        status: Job status
        current_epoch: Current training epoch
        metrics: Current metrics
        started_at: When the job started
        updated_at: When the job was last updated
    """
    
    id: str = ""
    model_architecture: str = ""
    status: str = "running"
    current_epoch: int = 0
    metrics: Dict[str, float] = field(default_factory=dict)
    started_at: Optional[str] = None
    updated_at: Optional[str] = None


@dataclass(frozen=True)
class TrainingConfig:
    """Configuration for training engine.
    
    Attributes:
        default_epochs: Default number of epochs
        default_batch_size: Default batch size
        default_learning_rate: Default learning rate
        checkpoint_interval: Epochs between checkpoints
        max_concurrent_jobs: Maximum concurrent training jobs
        auto_save_best: Whether to auto-save best model
    """
    
    default_epochs: int = 10
    default_batch_size: int = 32
    default_learning_rate: float = 0.001
    checkpoint_interval: int = 5
    max_concurrent_jobs: int = 1
    auto_save_best: bool = True
