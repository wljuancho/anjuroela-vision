"""Classification engine entities.

Domain entities for the classification engine.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4


@dataclass
class ClassificationResult:
    """Represents a single classification result.
    
    Attributes:
        result_id: Unique identifier for this result
        image_id: Identifier of the classified image
        predictions: List of predictions made
        top_prediction: The highest confidence prediction
        timestamp: When the classification was made
        model_version: Version of the model used
        processing_time_ms: Time taken to classify in milliseconds
        metadata: Additional result metadata
    """
    
    result_id: UUID = field(default_factory=uuid4)
    image_id: Optional[UUID] = None
    predictions: List[Dict[str, Any]] = field(default_factory=list)
    top_prediction: Optional[Dict[str, Any]] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)
    model_version: str = ""
    processing_time_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ClassificationSession:
    """Represents a classification session.
    
    Attributes:
        session_id: Unique identifier for this session
        start_time: When the session started
        end_time: When the session ended (None if ongoing)
        total_images: Total images classified
        model_name: Name of the model used
        configuration: Configuration used
    """
    
    session_id: UUID = field(default_factory=uuid4)
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    total_images: int = 0
    model_name: str = ""
    configuration: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ClassificationStatistics:
    """Statistics for classification operations.
    
    Attributes:
        average_confidence: Average confidence across all classifications
        class_distribution: Distribution of predicted classes
        average_processing_time_ms: Average processing time in milliseconds
        total_images_classified: Total images classified
    """
    
    average_confidence: float = 0.0
    class_distribution: Dict[str, int] = field(default_factory=dict)
    average_processing_time_ms: float = 0.0
    total_images_classified: int = 0
