"""Quality engine contracts.

This package contains all contract definitions for the quality engine.
"""

from .interfaces.quality_engine import IQualityEngine
from .dto.quality_dto import QualityInput, QualityOutput, QualityConfig
from .events.quality_events import (
    QualityAssessmentStarted,
    QualityAssessmentCompleted,
    QualityWarningRaised,
    QualityThresholdExceeded,
    QualityFailed,
)
from .exceptions.quality_exceptions import (
    QualityException,
    QualityInputException,
    QualityProcessingException,
    QualityConfigException,
    QualityTimeoutException,
    MetricNotSupportedError,
    ThresholdExceededException,
)

__all__ = [
    "IQualityEngine",
    "QualityInput",
    "QualityOutput",
    "QualityConfig",
    "QualityAssessmentStarted",
    "QualityAssessmentCompleted",
    "QualityWarningRaised",
    "QualityThresholdExceeded",
    "QualityFailed",
    "QualityException",
    "QualityInputException",
    "QualityProcessingException",
    "QualityConfigException",
    "QualityTimeoutException",
    "MetricNotSupportedError",
    "ThresholdExceededException",
]
