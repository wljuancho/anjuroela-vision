"""Quality engine module.

This module provides interfaces, entities, services, and controllers
for image and video quality assessment.
"""

from .contracts import (
    IQualityEngine,
    QualityInput,
    QualityOutput,
    QualityConfig,
    QualityAssessmentStarted,
    QualityAssessmentCompleted,
    QualityWarningRaised,
    QualityThresholdExceeded,
    QualityFailed,
    QualityException,
    QualityInputException,
    QualityProcessingException,
    QualityConfigException,
    QualityTimeoutException,
    MetricNotSupportedError,
    ThresholdExceededException,
)
from .entities import QualityAssessment, QualityIssueEntity, QualityThreshold
from .repositories import IQualityRepository
from .services import QualityService
from .controllers import IQualityController

__all__ = [
    # Interfaces
    "IQualityEngine",
    "IQualityRepository",
    "IQualityController",
    # DTOs
    "QualityInput",
    "QualityOutput",
    "QualityConfig",
    # Events
    "QualityAssessmentStarted",
    "QualityAssessmentCompleted",
    "QualityWarningRaised",
    "QualityThresholdExceeded",
    "QualityFailed",
    # Exceptions
    "QualityException",
    "QualityInputException",
    "QualityProcessingException",
    "QualityConfigException",
    "QualityTimeoutException",
    "MetricNotSupportedError",
    "ThresholdExceededException",
    # Entities
    "QualityAssessment",
    "QualityIssueEntity",
    "QualityThreshold",
    # Services
    "QualityService",
]
