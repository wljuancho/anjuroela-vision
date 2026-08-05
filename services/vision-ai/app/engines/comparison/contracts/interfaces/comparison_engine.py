"""Comparison engine interface.

Defines the contract for comparison engines that can
compare images or video frames.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional

from ...shared.interfaces import IEngine
from ..contracts.dto import ComparisonInput, ComparisonOutput


class IComparisonEngine(IEngine[ComparisonInput, ComparisonOutput]):
    """Interface for comparison engines.
    
    Comparison engines analyze two images or frames to determine
    their similarity and identify differences.
    """
    
    @abstractmethod
    async def compare(self, input_data: ComparisonInput) -> ComparisonOutput:
        """Compare the provided inputs.
        
        Args:
            input_data: Comparison input containing two images
            
        Returns:
            Comparison output with similarity score and diff
            
        Raises:
            ComparisonException: If comparison fails
        """
        pass
    
    @abstractmethod
    async def compare_batch(
        self, 
        input_data: List[ComparisonInput]
    ) -> List[ComparisonOutput]:
        """Compare multiple pairs of inputs.
        
        Args:
            input_data: List of comparison inputs
            
        Returns:
            List of comparison outputs
            
        Raises:
            ComparisonException: If batch comparison fails
        """
        pass
    
    @abstractmethod
    async def get_similarity_metrics(self) -> List[str]:
        """Get list of available similarity metrics.
        
        Returns:
            List of metric names (e.g., 'ssim', 'mse', 'cosine')
        """
        pass
    
    @abstractmethod
    async def set_similarity_threshold(self, threshold: float) -> None:
        """Set the similarity threshold for change detection.
        
        Args:
            threshold: Similarity threshold (0.0 to 1.0)
            
        Raises:
            ComparisonException: If threshold is invalid
        """
        pass
    
    @abstractmethod
    async def get_similarity_threshold(self) -> float:
        """Get the current similarity threshold.
        
        Returns:
            Current similarity threshold
        """
        pass
    
    @abstractmethod
    async def detect_changes(
        self, 
        input_data: ComparisonInput,
        sensitivity: float = 0.5,
    ) -> Dict[str, Any]:
        """Detect changes between two images.
        
        Args:
            input_data: Comparison input
            sensitivity: Detection sensitivity (0.0 to 1.0)
            
        Returns:
            Dictionary with change information
        """
        pass
