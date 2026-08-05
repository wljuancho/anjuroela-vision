"""Quality engine controller interface.

Controller contract for quality operations.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional

from ...shared.interfaces import IController
from ..contracts.dto.quality_dto import QualityInput, QualityOutput


class IQualityController(IController[QualityInput, QualityOutput]):
    """Controller interface for quality operations."""
    
    @abstractmethod
    async def assess_quality(self, input_data: QualityInput) -> QualityOutput:
        """Assess the quality of the provided input.
        
        Args:
            input_data: Quality input containing image or video data
            
        Returns:
            Quality output with assessment results
            
        Raises:
            QualityException: If quality assessment fails
        """
        pass
    
    @abstractmethod
    async def get_quality_metrics(self) -> List[str]:
        """Get list of available quality metrics.
        
        Returns:
            List of metric names
        """
        pass
    
    @abstractmethod
    async def set_quality_threshold(
        self, 
        metric_name: str,
        threshold: float
    ) -> None:
        """Set the quality threshold for a metric.
        
        Args:
            metric_name: Name of the metric
            threshold: Threshold value
        """
        pass
    
    @abstractmethod
    async def get_quality_thresholds(self) -> Dict[str, float]:
        """Get all quality thresholds.
        
        Returns:
            Dictionary of metric thresholds
        """
        pass
    
    @abstractmethod
    async def assess_batch(
        self, 
        input_data: List[QualityInput]
    ) -> List[QualityOutput]:
        """Assess quality for multiple inputs.
        
        Args:
            input_data: List of quality inputs
            
        Returns:
            List of quality outputs
        """
        pass
    
    @abstractmethod
    async def get_quality_history(
        self, 
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get the quality assessment history.
        
        Args:
            limit: Maximum number of entries
            
        Returns:
            List of quality history entries
        """
        pass
    
    @abstractmethod
    async def get_quality_statistics(
        self, 
        time_range: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Get quality statistics.
        
        Args:
            time_range: Optional time range filter
            
        Returns:
            Quality statistics
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> Dict[str, Any]:
        """Perform a health check on the quality engine.
        
        Returns:
            Health check results
        """
        pass
