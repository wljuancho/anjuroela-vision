"""Detection engine entities.

Domain entities for the detection engine.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ...shared.dto import DetectedObject, BoundingBox


@dataclass
class Detection:
    """Represents a single detection result.
    
    Attributes:
        detection_id: Unique identifier for this detection
        object: The detected object with bounding box and confidence
        timestamp: When the detection was made
        frame_number: Frame number where detection occurred
        source_id: Identifier of the detection source
        metadata: Additional detection metadata
    """
    
    detection_id: UUID = field(default_factory=uuid4)
    object: DetectedObject = field(default_factory=DetectedObject)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    frame_number: int = 0
    source_id: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DetectionSession:
    """Represents a detection session across multiple frames.
    
    Attributes:
        session_id: Unique identifier for this session
        source_id: Video source identifier
        start_time: When the session started
        end_time: When the session ended (None if ongoing)
        total_frames: Total frames processed
        total_detections: Total detections made
        configuration: Detection configuration used
    """
    
    session_id: UUID = field(default_factory=uuid4)
    source_id: str = ""
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    total_frames: int = 0
    total_detections: int = 0
    configuration: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DetectionStatistics:
    """Statistics for detection operations.
    
    Attributes:
        average_detections_per_frame: Average detections per frame
        average_confidence: Average confidence across all detections
        class_distribution: Distribution of detected classes
        processing_time_ms: Average processing time in milliseconds
        total_frames_processed: Total frames processed
    """
    
    average_detections_per_frame: float = 0.0
    average_confidence: float = 0.0
    class_distribution: Dict[str, int] = field(default_factory=dict)
    processing_time_ms: float = 0.0
    total_frames_processed: int = 0
