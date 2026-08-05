"""Base DTO classes for AI engines.

All engine inputs and outputs must extend these base classes
to ensure consistency and enable common processing patterns.
"""

from abc import ABC
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4


@dataclass(frozen=True)
class EngineInput(ABC):
    """Base class for all engine inputs.
    
    All engine input DTOs must extend this class. Provides common
    fields for request tracking and metadata.
    
    Attributes:
        request_id: Unique identifier for this request
        timestamp: When the request was created
        metadata: Additional request metadata
    """
    
    request_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class EngineOutput(ABC):
    """Base class for all engine outputs.
    
    All engine output DTOs must extend this class. Provides common
    fields for response tracking and processing metadata.
    
    Attributes:
        request_id: Original request identifier
        timestamp: When the output was generated
        processing_time_ms: Time taken to process in milliseconds
        success: Whether processing was successful
        error_message: Error message if processing failed
        metadata: Additional output metadata
    """
    
    request_id: UUID
    timestamp: datetime = field(default_factory=datetime.utcnow)
    processing_time_ms: float = 0.0
    success: bool = True
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class DetectedObject:
    """Represents a detected object in a frame.
    
    Attributes:
        object_id: Unique identifier for this detected object
        class_id: Class identifier for the object
        class_name: Human-readable class name
        confidence: Detection confidence score (0.0 to 1.0)
        bounding_box: Bounding box coordinates [x, y, width, height]
        attributes: Additional object attributes
    """
    
    object_id: UUID = field(default_factory=uuid4)
    class_id: int = 0
    class_name: str = ""
    confidence: float = 0.0
    bounding_box: List[float] = field(default_factory=list)
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class BoundingBox:
    """Represents a bounding box in an image.
    
    Attributes:
        x: X coordinate of top-left corner
        y: Y coordinate of top-left corner
        width: Width of the bounding box
        height: Height of the bounding box
    """
    
    x: float = 0.0
    y: float = 0.0
    width: float = 0.0
    height: float = 0.0


@dataclass(frozen=True)
class FrameReference:
    """Reference to a video frame.
    
    Attributes:
        frame_id: Unique identifier for the frame
        source_id: Identifier for the video source
        timestamp: When the frame was captured
        frame_number: Sequential frame number
        width: Frame width in pixels
        height: Frame height in pixels
    """
    
    frame_id: UUID = field(default_factory=uuid4)
    source_id: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    frame_number: int = 0
    width: int = 0
    height: int = 0
