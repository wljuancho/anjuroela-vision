"""Training engine entities.

Domain entities for training operations.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4


@dataclass
class TrainingResult:
    """Represents a training result.
    
    Attributes:
        id: Unique identifier for this result
        job_id: Training job identifier
        model_id: Trained model identifier
        metrics: Training metrics
        epochs_completed: Number of epochs completed
        training_time_seconds: Total training time
        created_at: Timestamp when the result was created
        metadata: Additional metadata
    """
    
    id: UUID = field(default_factory=uuid4)
    job_id: str = ""
    model_id: str = ""
    metrics: Dict[str, float] = field(default_factory=dict)
    epochs_completed: int = 0
    training_time_seconds: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TrainingJobEntity:
    """Represents a training job.
    
    Attributes:
        id: Unique identifier for this job
        model_architecture: Model architecture being trained
        status: Job status (running, completed, failed, cancelled)
        current_epoch: Current training epoch
        total_epochs: Total epochs to train
        metrics: Current metrics
        history: Training history
        created_at: Timestamp when the job was created
        updated_at: Timestamp when the job was last updated
        completed_at: Timestamp when the job completed
    """
    
    id: str = ""
    model_architecture: str = ""
    status: str = "running"
    current_epoch: int = 0
    total_epochs: int = 0
    metrics: Dict[str, float] = field(default_factory=dict)
    history: List[Dict[str, Any]] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


@dataclass
class Checkpoint:
    """Represents a training checkpoint.
    
    Attributes:
        id: Unique identifier for this checkpoint
        job_id: Training job identifier
        epoch: Epoch of the checkpoint
        path: Path to the checkpoint file
        metrics: Metrics at the checkpoint
        is_best: Whether this is the best checkpoint
        created_at: Timestamp when the checkpoint was saved
    """
    
    id: UUID = field(default_factory=uuid4)
    job_id: str = ""
    epoch: int = 0
    path: str = ""
    metrics: Dict[str, float] = field(default_factory=dict)
    is_best: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)
