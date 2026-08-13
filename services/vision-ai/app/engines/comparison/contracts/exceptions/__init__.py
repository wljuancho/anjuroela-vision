"""Comparison engine exceptions.

This module contains exception classes for the comparison engine.
"""

from .comparison_exceptions import (
    ComparisonException,
    ComparisonInputException,
    ComparisonProcessingException,
    ComparisonConfigException,
    ComparisonTimeoutException,
    ImageFormatException,
    MetricNotSupportedError,
)

__all__ = [
    "ComparisonException",
    "ComparisonInputException",
    "ComparisonProcessingException",
    "ComparisonConfigException",
    "ComparisonTimeoutException",
    "ImageFormatException",
    "MetricNotSupportedError",
]
