"""Quality engine exceptions.

Exception hierarchy for quality engine operations.
"""

from typing import Any, Dict, Optional


class QualityException(Exception):
    """Base exception for all quality engine errors."""
    
    def __init__(
        self,
        message: str = "Quality operation failed",
        error_code: str = "QUALITY_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class QualityInputException(QualityException):
    """Exception raised for invalid quality inputs."""
    
    def __init__(
        self,
        message: str = "Invalid quality input",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="QUALITY_INVALID_INPUT",
            details=details,
        )


class QualityProcessingException(QualityException):
    """Exception raised when quality processing fails."""
    
    def __init__(
        self,
        message: str = "Quality processing failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="QUALITY_PROCESSING_FAILED",
            details=details,
        )


class QualityConfigException(QualityException):
    """Exception raised for configuration errors."""
    
    def __init__(
        self,
        message: str = "Invalid quality configuration",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="QUALITY_CONFIG_ERROR",
            details=details,
        )


class QualityTimeoutException(QualityException):
    """Exception raised when quality operations time out."""
    
    def __init__(
        self,
        message: str = "Quality operation timed out",
        timeout_seconds: float = 0.0,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.timeout_seconds = timeout_seconds
        super().__init__(
            message=message,
            error_code="QUALITY_TIMEOUT",
            details={**(details or {}), "timeout_seconds": timeout_seconds},
        )


class MetricNotSupportedError(QualityException):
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
            error_code="QUALITY_METRIC_NOT_SUPPORTED",
            details={
                **(details or {}),
                "metric_name": metric_name,
                "supported_metrics": self.supported_metrics,
            },
        )


class ThresholdExceededException(QualityException):
    """Exception raised when quality threshold is exceeded."""
    
    def __init__(
        self,
        metric_name: str = "",
        value: float = 0.0,
        threshold: float = 0.0,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.metric_name = metric_name
        self.value = value
        self.threshold = threshold
        super().__init__(
            message=f"Quality threshold exceeded for {metric_name}: {value} < {threshold}",
            error_code="QUALITY_THRESHOLD_EXCEEDED",
            details={
                **(details or {}),
                "metric_name": metric_name,
                "value": value,
                "threshold": threshold,
            },
        )
