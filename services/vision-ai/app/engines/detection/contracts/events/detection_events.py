"""Detection engine events.

Events published by the detection engine to notify about
detection operations and results.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID

from ....shared.events import EngineEvent, ProcessingStarted, ProcessingCompleted


@dataclass(frozen=True)
class DetectionStarted(ProcessingStarted):
    """Event published when detection starts.
    
    Attributes:
        frame_id: Identifier of the frame being analyzed
        confidence_threshold: Confidence threshold being used
        class_filter: Optional class filter being applied
    """
    
    frame_id: Optional[UUID] = None
    confidence_threshold: float = 0.5
    class_filter: Optional[List[str]] = None


@dataclass(frozen=True)
class DetectionCompleted(ProcessingCompleted):
    """Event published when detection completes.
    
    Attributes:
        detected_count: Number of objects detected
        classes_detected: List of unique classes detected
        average_confidence: Average confidence of detections
        frame_id: Identifier of the analyzed frame
    """
    
    detected_count: int = 0
    classes_detected: List[str] = field(default_factory=list)
    average_confidence: float = 0.0
    frame_id: Optional[UUID] = None


@dataclass(frozen=True)
class DetectionFailed(EngineEvent):
    """Event published when detection fails.
    
    Attributes:
        error_code: Error code identifier
        error_message: Human-readable error message
        frame_id: Identifier of the frame that failed
        recoverable: Whether the error is recoverable
    """
    
    error_code: str = ""
    error_message: str = ""
    frame_id: Optional[UUID] = None
    recoverable: bool = False


@dataclass(frozen=True)
class DetectionThresholdChanged(EngineEvent):
    """Event published when confidence threshold changes.
    
    Attributes:
        old_threshold: Previous threshold value
        new_threshold: New threshold value
    """
    
    old_threshold: float = 0.0
    new_threshold: float = 0.0
