"""Learning engine entities.

Domain entities for learning operations.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4


@dataclass
class LearningResult:
    """Represents a learning result.
    
    Attributes:
        id: Unique identifier for this result
        session_id: Learning session identifier
        model_id: The adapted model identifier
        metrics: Learning metrics
        epochs_completed: Number of epochs completed
        improvement: Performance improvement achieved
        created_at: Timestamp when the result was created
        metadata: Additional metadata
    """
    
    id: UUID = field(default_factory=uuid4)
    session_id: str = ""
    model_id: str = ""
    metrics: Dict[str, float] = field(default_factory=dict)
    epochs_completed: int = 0
    improvement: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LearningSessionEntity:
    """Represents a learning session.
    
    Attributes:
        id: Unique identifier for this session
        model_id: The model being adapted
        status: Session status (active, paused, completed, failed)
        current_epoch: Current training epoch
        metrics: Current metrics
        history: Training history
        created_at: Timestamp when the session was created
        updated_at: Timestamp when the session was last updated
    """
    
    id: str = ""
    model_id: str = ""
    status: str = "active"
    current_epoch: int = 0
    metrics: Dict[str, float] = field(default_factory=dict)
    history: List[Dict[str, Any]] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class AdaptationResult:
    """Represents a model adaptation result.
    
    Attributes:
        id: Unique identifier for this adaptation
        model_id: The adapted model identifier
        version: New model version
        metrics: Adaptation metrics
        feedback_used: Feedback data used for adaptation
        created_at: Timestamp when the adaptation was performed
    """
    
    id: UUID = field(default_factory=uuid4)
    model_id: str = ""
    version: str = ""
    metrics: Dict[str, float] = field(default_factory=dict)
    feedback_used: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
