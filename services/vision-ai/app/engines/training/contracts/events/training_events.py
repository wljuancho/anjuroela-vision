"""Training engine events.

Events published by the training engine to notify about
training operations and progress.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, Optional

from ....shared.events import EngineEvent, ProcessingStarted, ProcessingCompleted


@dataclass(frozen=True)
class TrainingStarted(ProcessingStarted):
    """Event published when training starts.
    
    Attributes:
        job_id: Training job identifier
        model_architecture: Model being trained
        epochs: Number of epochs to train
    """
    
    job_id: str = ""
    model_architecture: str = ""
    epochs: int = 0


@dataclass(frozen=True)
class TrainingCompleted(ProcessingCompleted):
    """Event published when training completes.
    
    Attributes:
        job_id: Training job identifier
        model_id: Trained model identifier
        metrics: Final metrics
        checkpoint_path: Path to the best checkpoint
    """
    
    job_id: str = ""
    model_id: str = ""
    metrics: Dict[str, float] = field(default_factory=dict)
    checkpoint_path: str = ""


@dataclass(frozen=True)
class EpochCompleted(EngineEvent):
    """Event published when an epoch completes.
    
    Attributes:
        job_id: The training job identifier
        epoch: Completed epoch number
        metrics: Epoch metrics
    """
    
    job_id: str = ""
    epoch: int = 0
    metrics: Dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class TrainingFailed(EngineEvent):
    """Event published when training fails.
    
    Attributes:
        job_id: The failed job identifier
        model_architecture: Model being trained
        error_code: Error code identifier
        error_message: Human-readable error message
        recoverable: Whether the error is recoverable
    """
    
    job_id: str = ""
    model_architecture: str = ""
    error_code: str = ""
    error_message: str = ""
    recoverable: bool = False


@dataclass(frozen=True)
class CheckpointSaved(EngineEvent):
    """Event published when a checkpoint is saved.
    
    Attributes:
        job_id: The training job identifier
        epoch: Epoch of the checkpoint
        checkpoint_path: Path to the saved checkpoint
        metrics: Metrics at the checkpoint
    """
    
    job_id: str = ""
    epoch: int = 0
    checkpoint_path: str = ""
    metrics: Dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class TrainingCancelled(EngineEvent):
    """Event published when training is cancelled.
    
    Attributes:
        job_id: The cancelled job identifier
        reason: Reason for cancellation
    """
    
    job_id: str = ""
    reason: str = ""
