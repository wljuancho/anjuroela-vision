"""Classification engine interface.

Defines the contract for classification engines that can
categorize images or video frames.
"""

from abc import abstractmethod
from typing import List, Optional

from ...shared.interfaces import IEngine
from ..contracts.dto import ClassificationInput, ClassificationOutput


class IClassificationEngine(IEngine[ClassificationInput, ClassificationOutput]):
    """Interface for classification engines.
    
    Classification engines analyze images or frames to assign
    category labels with confidence scores.
    """
    
    @abstractmethod
    async def classify(self, input_data: ClassificationInput) -> ClassificationOutput:
        """Classify the provided input.
        
        Args:
            input_data: Classification input containing image data
            
        Returns:
            Classification output with predicted classes
            
        Raises:
            ClassificationException: If classification fails
        """
        pass
    
    @abstractmethod
    async def classify_batch(
        self, 
        input_data: List[ClassificationInput]
    ) -> List[ClassificationOutput]:
        """Classify multiple inputs.
        
        Args:
            input_data: List of classification inputs
            
        Returns:
            List of classification outputs
            
        Raises:
            ClassificationException: If batch classification fails
        """
        pass
    
    @abstractmethod
    async def get_supported_classes(self) -> List[str]:
        """Get list of classes this engine can classify.
        
        Returns:
            List of class names supported by this engine
        """
        pass
    
    @abstractmethod
    async def set_top_k(self, k: int) -> None:
        """Set the number of top predictions to return.
        
        Args:
            k: Number of top predictions
            
        Raises:
            ClassificationException: If k is invalid
        """
        pass
    
    @abstractmethod
    async def get_top_k(self) -> int:
        """Get the current top-k value.
        
        Returns:
            Current top-k value
        """
        pass
    
    @abstractmethod
    async def set_confidence_threshold(self, threshold: float) -> None:
        """Set the minimum confidence threshold.
        
        Args:
            threshold: Confidence threshold (0.0 to 1.0)
            
        Raises:
            ClassificationException: If threshold is invalid
        """
        pass
