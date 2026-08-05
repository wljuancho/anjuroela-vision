"""Comparison engine service base class.

Base service class for comparison engine operations.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ...shared.interfaces import IEngine
from ..contracts.dto.comparison_dto import ComparisonInput, ComparisonOutput, ComparisonConfig
from ..contracts.exceptions.comparison_exceptions import (
    ComparisonException,
    ComparisonProcessingException,
)
from ..entities.comparison_entity import ComparisonResult


class ComparisonService:
    """Base service class for comparison engines.
    
    Provides common functionality for comparison operations while
    delegating specific implementation to derived classes.
    """
    
    def __init__(self, config: Optional[ComparisonConfig] = None):
        """Initialize the comparison service.
        
        Args:
            config: Optional configuration for the service
        """
        self._config = config or ComparisonConfig()
    
    @property
    def config(self) -> ComparisonConfig:
        """Get the service configuration."""
        return self._config
    
    async def process(self, input_data: ComparisonInput) -> ComparisonOutput:
        """Process comparison input and return output.
        
        This method validates input, performs the comparison, and
        returns the result.
        
        Args:
            input_data: The comparison input
            
        Returns:
            The comparison output
            
        Raises:
            ComparisonException: If processing fails
        """
        await self._validate_input(input_data)
        return await self._perform_comparison(input_data)
    
    @abstractmethod
    async def _perform_comparison(
        self, 
        input_data: ComparisonInput
    ) -> ComparisonOutput:
        """Perform the actual comparison.
        
        Args:
            input_data: The validated input
            
        Returns:
            The comparison output
        """
        pass
    
    async def _validate_input(self, input_data: ComparisonInput) -> None:
        """Validate the comparison input.
        
        Args:
            input_data: The input to validate
            
        Raises:
            ComparisonException: If validation fails
        """
        if not input_data.source_image and not input_data.source_id:
            raise ComparisonProcessingException(
                "Either source_image or source_id must be provided"
            )
        if not input_data.target_image and not input_data.target_id:
            raise ComparisonProcessingException(
                "Either target_image or target_id must be provided"
            )
    
    def _calculate_diff_regions(
        self,
        similarity_score: float,
        threshold: float = 0.5,
    ) -> List[Dict[str, Any]]:
        """Calculate difference regions based on similarity score.
        
        Args:
            similarity_score: Overall similarity score
            threshold: Threshold for identifying regions
            
        Returns:
            List of difference regions
        """
        regions = []
        if similarity_score < threshold:
            regions.append({
                "change_type": "modification",
                "confidence": 1.0 - similarity_score,
            })
        return regions
    
    def _compute_overall_similarity(
        self, 
        metrics: Dict[str, float]
    ) -> float:
        """Compute overall similarity from individual metrics.
        
        Args:
            metrics: Dictionary of metric values
            
        Returns:
            Overall similarity score (0.0 to 1.0)
        """
        if not metrics:
            return 0.0
        
        weights = {
            "ssim": 0.4,
            "mse": 0.3,
            "cosine": 0.2,
            "psnr": 0.1,
        }
        
        weighted_sum = 0.0
        total_weight = 0.0
        
        for metric_name, value in metrics.items():
            weight = weights.get(metric_name, 0.1)
            weighted_sum += value * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    async def get_config(self) -> ComparisonConfig:
        """Get the current configuration.
        
        Returns:
            Current configuration
        """
        return self._config
    
    async def update_config(self, config: ComparisonConfig) -> None:
        """Update the service configuration.
        
        Args:
            config: New configuration
        """
        self._config = config
