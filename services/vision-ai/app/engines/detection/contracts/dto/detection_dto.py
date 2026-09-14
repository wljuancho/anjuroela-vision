"""Detection engine DTOs.

Data transfer objects for detection engine inputs and outputs.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ....shared.dto import EngineInput, EngineOutput, DetectedObject, FrameReference


@dataclass(frozen=True)
class DetectionInput(EngineInput):
    """Input data for detection operations.

    Attributes:
        frame: Reference to the frame to analyze
        frame_data: Optional raw frame pixel bytes (additive); required by real
            engines that perform actual inference
        confidence_threshold: Minimum confidence for detections
        class_filter: Optional filter for specific object classes
        max_detections: Maximum number of detections to return
        region_of_interest: Optional bounding box to limit detection area
    """

    frame: FrameReference = field(default_factory=FrameReference)
    frame_data: Optional[bytes] = None
    confidence_threshold: float = 0.5
    class_filter: Optional[List[str]] = None
    max_detections: int = 100
    region_of_interest: Optional[Dict[str, float]] = None


@dataclass(frozen=True)
class DetectionOutput(EngineOutput):
    """Output data from detection operations.
    
    Attributes:
        detected_objects: List of objects detected in the frame
        total_detections: Total number of detections before filtering
        frame_reference: Reference to the analyzed frame
        model_version: Version of the detection model used
    """
    
    detected_objects: List[DetectedObject] = field(default_factory=list)
    total_detections: int = 0
    frame_reference: Optional[FrameReference] = None
    model_version: str = ""


@dataclass(frozen=True)
class DetectionConfig:
    """Configuration for detection engine.
    
    Attributes:
        model_name: Name of the detection model
        model_path: Path to the model file
        confidence_threshold: Default confidence threshold
        nms_threshold: Non-maximum suppression threshold
        input_size: Expected input size [width, height]
        use_gpu: Whether to use GPU acceleration
    """
    
    model_name: str = ""
    model_path: str = ""
    confidence_threshold: float = 0.5
    nms_threshold: float = 0.4
    input_size: List[int] = field(default_factory=lambda: [640, 640])
    use_gpu: bool = True
