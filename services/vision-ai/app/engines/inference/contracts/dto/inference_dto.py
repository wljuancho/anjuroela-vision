"""Inference engine DTOs.

Data transfer objects for inference engine inputs and outputs.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ....shared.dto import EngineInput, EngineOutput


@dataclass(frozen=True)
class InferenceInput(EngineInput):
    """Input data for inference operations.
    
    Attributes:
        model_name: Name of the model to use
        input_data: Input data for the model
        input_shape: Expected input shape
        parameters: Additional inference parameters
        batch_size: Batch size for inference
    """
    
    model_name: str = ""
    input_data: Optional[bytes] = None
    input_shape: Optional[List[int]] = None
    parameters: Dict[str, Any] = field(default_factory=dict)
    batch_size: int = 1


@dataclass(frozen=True)
class InferenceOutput(EngineOutput):
    """Output data from inference operations.
    
    Attributes:
        predictions: Model predictions
        model_name: Name of the model used
        model_version: Version of the model
        latency_ms: Inference latency in milliseconds
        confidence_scores: Confidence scores for predictions
    """
    
    predictions: List[Any] = field(default_factory=list)
    model_name: str = ""
    model_version: str = ""
    latency_ms: float = 0.0
    confidence_scores: List[float] = field(default_factory=list)


@dataclass(frozen=True)
class ModelInfo:
    """Information about a loaded model.
    
    Attributes:
        model_name: Name of the model
        model_path: Path to the model file
        model_version: Version of the model
        input_shape: Expected input shape
        output_shape: Output shape
        parameters: Number of parameters
        memory_usage_mb: Memory usage in megabytes
        load_time_ms: Time to load the model in milliseconds
    """
    
    model_name: str = ""
    model_path: str = ""
    model_version: str = ""
    input_shape: List[int] = field(default_factory=list)
    output_shape: List[int] = field(default_factory=list)
    parameters: int = 0
    memory_usage_mb: float = 0.0
    load_time_ms: float = 0.0


@dataclass(frozen=True)
class InferenceConfig:
    """Configuration for inference engine.
    
    Attributes:
        default_model: Default model to use
        max_batch_size: Maximum batch size allowed
        timeout_ms: Inference timeout in milliseconds
        use_gpu: Whether to use GPU acceleration
        num_threads: Number of inference threads
        cache_size: Model cache size in MB
    """
    
    default_model: str = ""
    max_batch_size: int = 32
    timeout_ms: float = 5000.0
    use_gpu: bool = True
    num_threads: int = 4
    cache_size: int = 1024
