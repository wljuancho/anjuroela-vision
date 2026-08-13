"""Inference engine events.

Events published by the inference engine to notify about
model operations and inference results.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID

from ....shared.events import EngineEvent, ProcessingStarted, ProcessingCompleted


@dataclass(frozen=True)
class InferenceStarted(ProcessingStarted):
    """Event published when inference starts.
    
    Attributes:
        model_name: Name of the model being used
        input_shape: Shape of the input data
        batch_size: Batch size for inference
    """
    
    model_name: str = ""
    input_shape: List[int] = field(default_factory=list)
    batch_size: int = 1


@dataclass(frozen=True)
class InferenceCompleted(ProcessingCompleted):
    """Event published when inference completes.
    
    Attributes:
        model_name: Name of the model used
        output_shape: Shape of the output
        latency_ms: Inference latency in milliseconds
        num_predictions: Number of predictions returned
    """
    
    model_name: str = ""
    output_shape: List[int] = field(default_factory=list)
    latency_ms: float = 0.0
    num_predictions: int = 0


@dataclass(frozen=True)
class InferenceFailed(EngineEvent):
    """Event published when inference fails.
    
    Attributes:
        model_name: Name of the model that failed
        error_code: Error code identifier
        error_message: Human-readable error message
        recoverable: Whether the error is recoverable
    """
    
    model_name: str = ""
    error_code: str = ""
    error_message: str = ""
    recoverable: bool = False


@dataclass(frozen=True)
class ModelLoaded(EngineEvent):
    """Event published when a model is loaded.
    
    Attributes:
        model_name: Name of the loaded model
        model_path: Path to the model file
        load_time_ms: Time to load the model in milliseconds
        memory_usage_mb: Memory usage in megabytes
    """
    
    model_name: str = ""
    model_path: str = ""
    load_time_ms: float = 0.0
    memory_usage_mb: float = 0.0


@dataclass(frozen=True)
class ModelUnloaded(EngineEvent):
    """Event published when a model is unloaded.
    
    Attributes:
        model_name: Name of the unloaded model
        reason: Reason for unloading
    """
    
    model_name: str = ""
    reason: str = ""


@dataclass(frozen=True)
class ModelLoadFailed(EngineEvent):
    """Event published when a model fails to load.
    
    Attributes:
        model_name: Name of the model that failed to load
        model_path: Path to the model file
        error_message: Error message
    """
    
    model_name: str = ""
    model_path: str = ""
    error_message: str = ""
