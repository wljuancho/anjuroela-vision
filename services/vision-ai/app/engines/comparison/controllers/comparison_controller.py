"""Comparison engine controller interface.

Controller contract for comparison operations.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ...shared.interfaces import IController
from ..contracts.dto.comparison_dto import ComparisonInput, ComparisonOutput


class IComparisonController(IController[ComparisonInput, ComparisonOutput]):
    """Controller interface for comparison operations."""
    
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
    async def detect_changes(
        self, 
        source_id: UUID,
        target_id: UUID,
        sensitivity: float = 0.5,
    ) -> Dict[str, Any]:
        """Detect changes between two images.
        
        Args:
            source_id: Identifier of the source image
            target_id: Identifier of the target image
            sensitivity: Detection sensitivity (0.0 to 1.0)
            
        Returns:
            Dictionary with change information
        """
        pass
    
    @abstractmethod
    async def get_similarity_metrics(self) -> List[str]:
        """Get list of available similarity metrics.
        
        Returns:
            List of metric names
        """
        pass
    
    @abstractmethod
    async def get_comparison_history(
        self, 
        source_id: Optional[UUID] = None,
        target_id: Optional[UUID] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Get comparison history.
        
        Args:
            source_id: Optional source image filter
            target_id: Optional target image filter
            limit: Maximum number of results
            
        Returns:
            List of comparison history entries
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> Dict[str, Any]:
        """Perform a health check on the comparison engine.
        
        Returns:
            Health check results
        """
        pass
