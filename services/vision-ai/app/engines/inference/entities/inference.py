"""Inference engine entities.

Domain entities for the inference engine.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4


@dataclass
class InferenceResult:
    """Represents a single inference result.
    
    Attributes:
        result_id: Unique identifier for this result
        model_name: Name of the model used
        predictions: Model predictions
        confidence_scores: Confidence scores
        latency_ms: Inference latency in milliseconds
        timestamp: When the inference was performed
        input_shape: Shape of the input
        output_shape: Shape of the output
        metadata: Additional result metadata
    """
    
    result_id: UUID = field(default_factory=uuid4)
    model_name: str = ""
    predictions: List[Any] = field(default_factory=list)
    confidence_scores: List[float] = field(default_factory=list)
    latency_ms: float = 0.0
    timestamp: datetime = field(default_factory=datetime.utcnow)
    input_shape: List[int] = field(default_factory=list)
    output_shape: List[int] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class InferenceSession:
    """Represents an inference session.
    
    Attributes:
        session_id: Unique identifier for this session
        start_time: When the session started
        end_time: When the session ended (None if ongoing)
        total_inferences: Total inferences performed
        models_used: List of models used in this session
        configuration: Configuration used
    """
    
    session_id: UUID = field(default_factory=uuid4)
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    total_inferences: int = 0
    models_used: List[str] = field(default_factory=list)
    configuration: Dict[str, Any] = field(default_factory=dict)


@dataclass
class InferenceStatistics:
    """Statistics for inference operations.
    
    Attributes:
        average_latency_ms: Average inference latency
        total_inferences: Total inferences performed
        average_confidence: Average confidence score
        model_usage: Usage count per model
        throughput_per_second: Inferences per second
    """
    
    average_latency_ms: float = 0.0
    total_inferences: int = 0
    average_confidence: float = 0.0
    model_usage: Dict[str, int] = field(default_factory=dict)
    throughput_per_second: float = 0.0


@dataclass
class LoadedModel:
    """Represents a loaded model in memory.
    
    Attributes:
        model_id: Unique identifier for this loaded model
        model_name: Name of the model
        model_path: Path to the model file
        load_time: When the model was loaded
        memory_usage_mb: Memory usage in megabytes
        reference_count: Number of active references
        last_used: When the model was last used
        metadata: Additional model metadata
    """
    
    model_id: UUID = field(default_factory=uuid4)
    model_name: str = ""
    model_path: str = ""
    load_time: datetime = field(default_factory=datetime.utcnow)
    memory_usage_mb: float = 0.0
    reference_count: int = 0
    last_used: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)
