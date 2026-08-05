"""Comparison engine exceptions.

Exception hierarchy for comparison engine operations.
"""

from typing import Any, Dict, Optional


class ComparisonException(Exception):
    """Base exception for all comparison engine errors."""
    
    def __init__(
        self,
        message: str = "Comparison operation failed",
        error_code: str = "COMPARISON_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class ComparisonInputException(ComparisonException):
    """Exception raised for invalid comparison inputs."""
    
    def __init__(
        self,
        message: str = "Invalid comparison input",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="COMPARISON_INVALID_INPUT",
            details=details,
        )


class ComparisonProcessingException(ComparisonException):
    """Exception raised when comparison processing fails."""
    
    def __init__(
        self,
        message: str = "Comparison processing failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="COMPARISON_PROCESSING_FAILED",
            details=details,
        )


class ComparisonConfigException(ComparisonException):
    """Exception raised for configuration errors."""
    
    def __init__(
        self,
        message: str = "Invalid comparison configuration",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="COMPARISON_CONFIG_ERROR",
            details=details,
        )


class ComparisonTimeoutException(ComparisonException):
    """Exception raised when comparison times out."""
    
    def __init__(
        self,
        message: str = "Comparison operation timed out",
        timeout_seconds: float = 0.0,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.timeout_seconds = timeout_seconds
        super().__init__(
            message=message,
            error_code="COMPARISON_TIMEOUT",
            details={**(details or {}), "timeout_seconds": timeout_seconds},
        )


class ImageFormatException(ComparisonException):
    """Exception raised for invalid image formats."""
    
    def __init__(
        self,
        message: str = "Invalid image format",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="COMPARISON_INVALID_IMAGE",
            details=details,
        )


class MetricNotSupportedError(ComparisonException):
    """Exception raised when a metric is not supported."""
    
    def __init__(
        self,
        metric_name: str = "",
        supported_metrics: Optional[list] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.metric_name = metric_name
        self.supported_metrics = supported_metrics or []
        super().__init__(
            message=f"Metric not supported: {metric_name}",
            error_code="COMPARISON_METRIC_NOT_SUPPORTED",
            details={
                **(details or {}),
                "metric_name": metric_name,
                "supported_metrics": self.supported_metrics,
            },
        )
