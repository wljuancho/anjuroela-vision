"""Comparison engine contracts.

This package contains all contract definitions for the comparison engine.
"""

from .interfaces.comparison_engine import IComparisonEngine
from .dto.comparison_dto import ComparisonInput, ComparisonOutput, ComparisonConfig
from .events.comparison_events import (
    ComparisonStarted,
    ComparisonCompleted,
    ComparisonFailed,
    SignificantChangeDetected,
)
from .exceptions.comparison_exceptions import (
    ComparisonException,
    ComparisonInputException,
    ComparisonProcessingException,
    ComparisonConfigException,
    ComparisonTimeoutException,
    ImageFormatException,
    MetricNotSupportedError,
)

__all__ = [
    "IComparisonEngine",
    "ComparisonInput",
    "ComparisonOutput",
    "ComparisonConfig",
    "ComparisonStarted",
    "ComparisonCompleted",
    "ComparisonFailed",
    "SignificantChangeDetected",
    "ComparisonException",
    "ComparisonInputException",
    "ComparisonProcessingException",
    "ComparisonConfigException",
    "ComparisonTimeoutException",
    "ImageFormatException",
    "MetricNotSupportedError",
]
