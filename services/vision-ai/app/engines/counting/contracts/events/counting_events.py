"""Counting engine events.

Events published by the counting engine to notify about
counting operations and threshold events.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID

from ....shared.events import EngineEvent, ProcessingStarted, ProcessingCompleted


@dataclass(frozen=True)
class CountingStarted(ProcessingStarted):
    """Event published when counting starts.
    
    Attributes:
        category_field: Field being used for grouping
        object_count: Number of objects to count
    """
    
    category_field: str = ""
    object_count: int = 0


@dataclass(frozen=True)
class CountingCompleted(ProcessingCompleted):
    """Event published when counting completes.
    
    Attributes:
        total_count: Total objects counted
        category_counts: Counts by category
        statistics: Statistical summary
    """
    
    total_count: int = 0
    category_counts: Dict[str, int] = field(default_factory=dict)
    statistics: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class CountingFailed(EngineEvent):
    """Event published when counting fails.
    
    Attributes:
        error_code: Error code identifier
        error_message: Human-readable error message
        recoverable: Whether the error is recoverable
    """
    
    error_code: str = ""
    error_message: str = ""
    recoverable: bool = False


@dataclass(frozen=True)
class ThresholdReached(EngineEvent):
    """Event published when a counting threshold is reached.
    
    Attributes:
        threshold_type: Type of threshold reached
        threshold_value: Value of the threshold
        current_value: Current count value
        category: Category that triggered the threshold
    """
    
    threshold_type: str = ""
    threshold_value: float = 0.0
    current_value: int = 0
    category: str = ""


@dataclass(frozen=True)
class CountingReset(EngineEvent):
    """Event published when counters are reset.
    
    Attributes:
        reset_reason: Reason for resetting
        previous_counts: Counts before reset
    """
    
    reset_reason: str = ""
    previous_counts: Dict[str, int] = field(default_factory=dict)
