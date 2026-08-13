"""Classification engine DTOs.

Data transfer objects for classification engine inputs and outputs.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ....shared.dto import EngineInput, EngineOutput


@dataclass(frozen=True)
class ClassificationInput(EngineInput):
    """Input data for classification operations.
    
    Attributes:
        image_data: Image data or reference
        image_id: Identifier for the image
        top_k: Number of top predictions to return
        label_filter: Optional filter for specific labels
        region_of_interest: Optional bounding box to classify
    """
    
    image_data: Optional[bytes] = None
    image_id: Optional[UUID] = None
    top_k: int = 5
    label_filter: Optional[List[str]] = None
    region_of_interest: Optional[Dict[str, float]] = None


@dataclass(frozen=True)
class ClassificationOutput(EngineOutput):
    """Output data from classification operations.
    
    Attributes:
        predictions: List of classification predictions
        top_prediction: The highest confidence prediction
        model_version: Version of the classification model used
    """
    
    predictions: List[ClassificationPrediction] = field(default_factory=list)
    top_prediction: Optional[ClassificationPrediction] = None
    model_version: str = ""


@dataclass(frozen=True)
class ClassificationPrediction:
    """A single classification prediction.
    
    Attributes:
        class_name: Predicted class name
        class_id: Class identifier
        confidence: Confidence score (0.0 to 1.0)
        attributes: Additional prediction attributes
    """
    
    class_name: str = ""
    class_id: int = 0
    confidence: float = 0.0
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ClassificationConfig:
    """Configuration for classification engine.
    
    Attributes:
        model_name: Name of the classification model
        model_path: Path to the model file
        input_size: Expected input size [width, height]
        top_k: Default number of top predictions
        confidence_threshold: Default confidence threshold
        use_gpu: Whether to use GPU acceleration
    """
    
    model_name: str = ""
    model_path: str = ""
    input_size: List[int] = field(default_factory=lambda: [224, 224])
    top_k: int = 5
    confidence_threshold: float = 0.5
    use_gpu: bool = True
