"""Counting engine entities.

Domain entities for the counting engine.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4


@dataclass
class CountingResult:
    """Represents a single counting result.
    
    Attributes:
        result_id: Unique identifier for this result
        timestamp: When the counting was performed
        total_count: Total objects counted
        category_counts: Counts grouped by category
        statistics: Statistical information
        metadata: Additional result metadata
    """
    
    result_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    total_count: int = 0
    category_counts: Dict[str, int] = field(default_factory=dict)
    statistics: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CountingSession:
    """Represents a counting session.
    
    Attributes:
        session_id: Unique identifier for this session
        start_time: When the session started
        end_time: When the session ended (None if ongoing)
        total_counts: Total counting operations performed
        configuration: Configuration used
    """
    
    session_id: UUID = field(default_factory=uuid4)
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    total_counts: int = 0
    configuration: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CountingThreshold:
    """Represents a counting threshold.
    
    Attributes:
        threshold_id: Unique identifier for this threshold
        threshold_type: Type of threshold (e.g., 'max', 'min', 'alert')
        value: Threshold value
        category: Optional category to apply threshold to
        enabled: Whether the threshold is active
        last_triggered: When the threshold was last triggered
    """
    
    threshold_id: UUID = field(default_factory=uuid4)
    threshold_type: str = "max"
    value: float = 0.0
    category: Optional[str] = None
    enabled: bool = True
    last_triggered: Optional[datetime] = None


@dataclass
class CountingHistory:
    """Historical counting data.
    
    Attributes:
        history_id: Unique identifier for this history entry
        timestamp: When the count was recorded
        total_count: Total count at this time
        category_counts: Counts by category
        source: Source of the counting data
    """
    
    history_id: UUID = field(default_factory=uuid4)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    total_count: int = 0
    category_counts: Dict[str, int] = field(default_factory=dict)
    source: str = ""
