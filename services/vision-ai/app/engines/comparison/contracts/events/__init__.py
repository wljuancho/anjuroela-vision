"""Comparison engine events.

This module contains event contracts for the comparison engine.
"""

from .comparison_events import (
    ComparisonStarted,
    ComparisonCompleted,
    ComparisonFailed,
    SignificantChangeDetected,
)

__all__ = [
    "ComparisonStarted",
    "ComparisonCompleted",
    "ComparisonFailed",
    "SignificantChangeDetected",
]
