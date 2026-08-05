"""Quality engine service base class.

Base service class for quality engine operations.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ...shared.interfaces import IEngine
from ..contracts.dto.quality_dto import QualityInput, QualityOutput, QualityConfig
from ..contracts.exceptions.quality_exceptions import (
    QualityException,
    QualityProcessingException,
    MetricNotSupportedError,
)
from ..entities.quality_entity import QualityAssessment, QualityIssueEntity


class QualityService:
    """Base service class for quality engines.
    
    Provides common functionality for quality operations while
    delegating specific implementation to derived classes.
    """
    
    def __init__(self, config: Optional[QualityConfig] = None):
        """Initialize the quality service.
        
        Args:
            config: Optional configuration for the service
        """
        self._config = config or QualityConfig()
        self._thresholds: Dict[str, float] = {}
    
    @property
    def config(self) -> QualityConfig:
        """Get the service configuration."""
        return self._config
    
    async def process(self, input_data: QualityInput) -> QualityOutput:
        """Process quality input and return output.
        
        This method validates input, performs quality assessment, and
        returns the result.
        
        Args:
            input_data: The quality input
            
        Returns:
            The quality output
            
        Raises:
            QualityException: If processing fails
        """
        await self._validate_input(input_data)
        return await self._assess_quality(input_data)
    
    @abstractmethod
    async def _assess_quality(
        self, 
        input_data: QualityInput
    ) -> QualityOutput:
        """Perform the actual quality assessment.
        
        Args:
            input_data: The validated input
            
        Returns:
            The quality output
        """
        pass
    
    async def _validate_input(self, input_data: QualityInput) -> None:
        """Validate the quality input.
        
        Args:
            input_data: The input to validate
            
        Raises:
            QualityException: If validation fails
        """
        if not input_data.image_data and not input_data.video_data:
            raise QualityProcessingException(
                "Either image_data or video_data must be provided"
            )
        
        for metric in input_data.metrics:
            if metric not in self._config.default_metrics:
                raise MetricNotSupportedError(
                    metric_name=metric,
                    supported_metrics=self._config.default_metrics,
                )
    
    def _calculate_overall_score(
        self, 
        metrics: Dict[str, float]
    ) -> float:
        """Calculate overall quality score from individual metrics.
        
        Args:
            metrics: Dictionary of metric values
            
        Returns:
            Overall quality score (0.0 to 1.0)
        """
        if not metrics:
            return 0.0
        
        weights = {
            "blur": 0.3,
            "noise": 0.3,
            "exposure": 0.2,
            "contrast": 0.1,
            "sharpness": 0.1,
        }
        
        weighted_sum = 0.0
        total_weight = 0.0
        
        for metric_name, value in metrics.items():
            weight = weights.get(metric_name, 0.1)
            weighted_sum += value * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    def _check_acceptability(
        self, 
        overall_score: float
    ) -> bool:
        """Check if quality is acceptable based on threshold.
        
        Args:
            overall_score: Overall quality score
            
        Returns:
            True if quality is acceptable
        """
        threshold = self._thresholds.get(
            "overall", 
            self._config.default_threshold
        )
        return overall_score >= threshold
    
    def _generate_recommendations(
        self, 
        metrics: Dict[str, float],
        issues: List[Dict[str, Any]]
    ) -> List[str]:
        """Generate quality improvement recommendations.
        
        Args:
            metrics: Metric values
            issues: Detected issues
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        for issue in issues:
            issue_type = issue.get("issue_type", "")
            severity = issue.get("severity", "medium")
            
            if issue_type == "blur" and severity in ["high", "critical"]:
                recommendations.append("Consider using a tripod or faster shutter speed")
            elif issue_type == "noise" and severity in ["high", "critical"]:
                recommendations.append("Consider using lower ISO or better lighting")
            elif issue_type == "exposure" and severity in ["high", "critical"]:
                recommendations.append("Adjust camera exposure settings")
        
        return recommendations
    
    async def set_threshold(
        self, 
        metric_name: str,
        threshold: float
    ) -> None:
        """Set the quality threshold for a metric.
        
        Args:
            metric_name: Name of the metric
            threshold: Threshold value
        """
        self._thresholds[metric_name] = threshold
    
    async def get_thresholds(self) -> Dict[str, float]:
        """Get all quality thresholds.
        
        Returns:
            Dictionary of metric thresholds
        """
        return self._thresholds.copy()
    
    async def get_config(self) -> QualityConfig:
        """Get the current configuration.
        
        Returns:
            Current configuration
        """
        return self._config
    
    async def update_config(self, config: QualityConfig) -> None:
        """Update the service configuration.
        
        Args:
            config: New configuration
        """
        self._config = config
