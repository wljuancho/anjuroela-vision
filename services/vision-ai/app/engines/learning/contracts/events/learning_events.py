"""Learning engine events.

Events published by the learning engine to notify about
learning operations and model adaptation.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, Optional

from ....shared.events import EngineEvent, ProcessingStarted, ProcessingCompleted


@dataclass(frozen=True)
class LearningStarted(ProcessingStarted):
    """Event published when learning starts.
    
    Attributes:
        session_id: Learning session identifier
        model_id: The model being adapted
        epochs: Number of epochs to train
    """
    
    session_id: str = ""
    model_id: str = ""
    epochs: int = 0


@dataclass(frozen=True)
class LearningCompleted(ProcessingCompleted):
    """Event published when learning completes.
    
    Attributes:
        session_id: Learning session identifier
        model_id: The adapted model identifier
        metrics: Final metrics
        improvement: Performance improvement
    """
    
    session_id: str = ""
    model_id: str = ""
    metrics: Dict[str, float] = field(default_factory=dict)
    improvement: float = 0.0


@dataclass(frozen=True)
class ModelAdapted(EngineEvent):
    """Event published when a model is adapted.
    
    Attributes:
        model_id: The adapted model identifier
        version: New model version
        metrics: Adaptation metrics
    """
    
    model_id: str = ""
    version: str = ""
    metrics: Dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class LearningPaused(EngineEvent):
    """Event published when learning is paused.
    
    Attributes:
        session_id: The paused session identifier
        epoch: Epoch when paused
        reason: Reason for pausing
    """
    
    session_id: str = ""
    epoch: int = 0
    reason: str = ""


@dataclass(frozen=True)
class LearningFailed(EngineEvent):
    """Event published when learning fails.
    
    Attributes:
        session_id: The failed session identifier
        model_id: The model being adapted
        error_code: Error code identifier
        error_message: Human-readable error message
        recoverable: Whether the error is recoverable
    """
    
    session_id: str = ""
    model_id: str = ""
    error_code: str = ""
    error_message: str = ""
    recoverable: bool = False


@dataclass(frozen=True)
class EpochCompleted(EngineEvent):
    """Event published when an epoch completes.
    
    Attributes:
        session_id: The learning session identifier
        epoch: Completed epoch number
        metrics: Epoch metrics
    """
    
    session_id: str = ""
    epoch: int = 0
    metrics: Dict[str, float] = field(default_factory=dict)
