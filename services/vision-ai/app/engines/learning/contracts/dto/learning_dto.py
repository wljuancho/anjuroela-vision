"""Learning engine DTOs.

Data transfer objects for learning engine inputs and outputs.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ....shared.dto import EngineInput, EngineOutput


@dataclass(frozen=True)
class LearningInput(EngineInput):
    """Input data for learning operations.
    
    Attributes:
        training_data: Data for learning
        model_id: Optional model identifier to adapt
        learning_rate: Learning rate for adaptation
        batch_size: Batch size for processing
        epochs: Number of epochs to train
        validation_split: Fraction of data for validation
        feedback: Optional feedback data
    """
    
    training_data: Optional[Dict[str, Any]] = None
    model_id: Optional[str] = None
    learning_rate: float = 0.001
    batch_size: int = 32
    epochs: int = 10
    validation_split: float = 0.2
    feedback: Optional[Dict[str, Any]] = None


@dataclass(frozen=True)
class LearningOutput(EngineOutput):
    """Output data from learning operations.
    
    Attributes:
        session_id: Learning session identifier
        model_id: Adapted model identifier
        metrics: Learning metrics
        epochs_completed: Number of epochs completed
        improvement: Performance improvement achieved
        status: Learning status (completed, paused, failed)
    """
    
    session_id: str = ""
    model_id: str = ""
    metrics: Dict[str, float] = field(default_factory=dict)
    epochs_completed: int = 0
    improvement: float = 0.0
    status: str = "completed"


@dataclass(frozen=True)
class LearningSession:
    """Represents a learning session.
    
    Attributes:
        id: Unique identifier for this session
        model_id: The model being adapted
        status: Session status
        metrics: Current metrics
        started_at: When the session started
        updated_at: When the session was last updated
    """
    
    id: str = ""
    model_id: str = ""
    status: str = "active"
    metrics: Dict[str, float] = field(default_factory=dict)
    started_at: Optional[str] = None
    updated_at: Optional[str] = None


@dataclass(frozen=True)
class LearningConfig:
    """Configuration for learning engine.
    
    Attributes:
        default_learning_rate: Default learning rate
        default_batch_size: Default batch size
        default_epochs: Default number of epochs
        max_epochs: Maximum allowed epochs
        early_stopping_patience: Epochs to wait for improvement
        checkpoint_interval: Epochs between checkpoints
    """
    
    default_learning_rate: float = 0.001
    default_batch_size: int = 32
    default_epochs: int = 10
    max_epochs: int = 1000
    early_stopping_patience: int = 10
    checkpoint_interval: int = 5
