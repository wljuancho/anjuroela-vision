"""Detection engine interface.

Defines the contract for object detection engines that can
identify and locate objects in video frames.
"""

from abc import abstractmethod
from typing import List, Optional

from ...shared.interfaces import IEngine
from ..contracts.dto import DetectionInput, DetectionOutput


class IDetectionEngine(IEngine[DetectionInput, DetectionOutput]):
    """Interface for object detection engines.
    
    Detection engines analyze video frames to identify and locate
    objects, returning bounding boxes and confidence scores.
    """
    
    @abstractmethod
    async def detect(self, input_data: DetectionInput) -> DetectionOutput:
        """Detect objects in the provided frame.
        
        Args:
            input_data: Detection input containing frame data and parameters
            
        Returns:
            Detection output with detected objects and metadata
            
        Raises:
            DetectionException: If detection fails
        """
        pass
    
    @abstractmethod
    async def detect_batch(
        self, 
        input_data: List[DetectionInput]
    ) -> List[DetectionOutput]:
        """Detect objects in multiple frames.
        
        Args:
            input_data: List of detection inputs
            
        Returns:
            List of detection outputs
            
        Raises:
            DetectionException: If batch detection fails
        """
        pass
    
    @abstractmethod
    async def get_supported_classes(self) -> List[str]:
        """Get list of object classes this engine can detect.
        
        Returns:
            List of class names supported by this engine
        """
        pass
    
    @abstractmethod
    async def set_confidence_threshold(self, threshold: float) -> None:
        """Set the minimum confidence threshold for detections.
        
        Args:
            threshold: Confidence threshold (0.0 to 1.0)
            
        Raises:
            DetectionException: If threshold is invalid
        """
        pass
    
    @abstractmethod
    async def get_confidence_threshold(self) -> float:
        """Get the current confidence threshold.
        
        Returns:
            Current confidence threshold
        """
        pass
