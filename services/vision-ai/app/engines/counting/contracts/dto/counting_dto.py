"""Counting engine DTOs.

Data transfer objects for counting engine inputs and outputs.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ....shared.dto import EngineInput, EngineOutput, DetectedObject


@dataclass(frozen=True)
class CountingInput(EngineInput):
    """Input data for counting operations.
    
    Attributes:
        objects: List of objects to count
        category_field: Field to group objects by
        spatial_filter: Optional spatial region to count within
        confidence_threshold: Minimum confidence for counting
        time_window: Time window for counting (seconds)
    """
    
    objects: List[DetectedObject] = field(default_factory=list)
    category_field: str = "class_name"
    spatial_filter: Optional[Dict[str, float]] = None
    confidence_threshold: float = 0.5
    time_window: Optional[float] = None


@dataclass(frozen=True)
class CountingOutput(EngineOutput):
    """Output data from counting operations.
    
    Attributes:
        total_count: Total number of objects counted
        category_counts: Counts grouped by category
        statistics: Statistical information about the counts
        thresholds_reached: List of thresholds that were reached
    """
    
    total_count: int = 0
    category_counts: Dict[str, int] = field(default_factory=dict)
    statistics: CountingStatistics = field(default_factory=lambda: CountingStatistics())
    thresholds_reached: List[Dict[str, Any]] = field(default_factory=list)


@dataclass(frozen=True)
class CountingStatistics:
    """Statistical information about counting results.
    
    Attributes:
        mean: Mean count
        variance: Variance of counts
        min_count: Minimum count observed
        max_count: Maximum count observed
        trend: Trend direction (increasing, decreasing, stable)
        density: Objects per unit area
    """
    
    mean: float = 0.0
    variance: float = 0.0
    min_count: int = 0
    max_count: int = 0
    trend: str = "stable"
    density: float = 0.0


@dataclass(frozen=True)
class CountingConfig:
    """Configuration for counting engine.
    
    Attributes:
        default_category_field: Default field for grouping
        confidence_threshold: Default confidence threshold
        time_window: Default time window (seconds)
        thresholds: Default threshold values
        history_size: Number of historical counts to keep
    """
    
    default_category_field: str = "class_name"
    confidence_threshold: float = 0.5
    time_window: float = 60.0
    thresholds: Dict[str, float] = field(default_factory=dict)
    history_size: int = 100
