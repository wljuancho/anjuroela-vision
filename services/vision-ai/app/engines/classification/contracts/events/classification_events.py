"""Classification engine events.

Events published by the classification engine to notify about
classification operations and results.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID

from ....shared.events import EngineEvent, ProcessingStarted, ProcessingCompleted


@dataclass(frozen=True)
class ClassificationStarted(ProcessingStarted):
    """Event published when classification starts.
    
    Attributes:
        image_id: Identifier of the image being classified
        top_k: Number of top predictions requested
    """
    
    image_id: Optional[UUID] = None
    top_k: int = 5


@dataclass(frozen=True)
class ClassificationCompleted(ProcessingCompleted):
    """Event published when classification completes.
    
    Attributes:
        predicted_class: Top predicted class
        confidence: Confidence of top prediction
        num_predictions: Number of predictions returned
        image_id: Identifier of the classified image
    """
    
    predicted_class: str = ""
    confidence: float = 0.0
    num_predictions: int = 0
    image_id: Optional[UUID] = None


@dataclass(frozen=True)
class ClassificationFailed(EngineEvent):
    """Event published when classification fails.
    
    Attributes:
        error_code: Error code identifier
        error_message: Human-readable error message
        image_id: Identifier of the image that failed
        recoverable: Whether the error is recoverable
    """
    
    error_code: str = ""
    error_message: str = ""
    image_id: Optional[UUID] = None
    recoverable: bool = False


@dataclass(frozen=True)
class ModelLoaded(EngineEvent):
    """Event published when a classification model is loaded.
    
    Attributes:
        model_name: Name of the loaded model
        model_version: Version of the loaded model
    """
    
    model_name: str = ""
    model_version: str = ""


@dataclass(frozen=True)
class ModelUnloaded(EngineEvent):
    """Event published when a classification model is unloaded.
    
    Attributes:
        model_name: Name of the unloaded model
        reason: Reason for unloading
    """
    
    model_name: str = ""
    reason: str = ""
