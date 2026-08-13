"""Comparison engine events.

Events published by the comparison engine to notify about
comparison operations and results.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID

from ....shared.events import EngineEvent, ProcessingStarted, ProcessingCompleted


@dataclass(frozen=True)
class ComparisonStarted(ProcessingStarted):
    """Event published when comparison starts.
    
    Attributes:
        source_id: Identifier of the source image
        target_id: Identifier of the target image
        metrics: Metrics being computed
    """
    
    source_id: Optional[UUID] = None
    target_id: Optional[UUID] = None
    metrics: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class ComparisonCompleted(ProcessingCompleted):
    """Event published when comparison completes.
    
    Attributes:
        similarity_score: Overall similarity score
        changes_detected: Whether changes were detected
        num_diff_regions: Number of diff regions found
        metrics: Computed metrics
    """
    
    similarity_score: float = 0.0
    changes_detected: bool = False
    num_diff_regions: int = 0
    metrics: Dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class ComparisonFailed(EngineEvent):
    """Event published when comparison fails.
    
    Attributes:
        source_id: Identifier of the source image
        target_id: Identifier of the target image
        error_code: Error code identifier
        error_message: Human-readable error message
        recoverable: Whether the error is recoverable
    """
    
    source_id: Optional[UUID] = None
    target_id: Optional[UUID] = None
    error_code: str = ""
    error_message: str = ""
    recoverable: bool = False


@dataclass(frozen=True)
class SignificantChangeDetected(EngineEvent):
    """Event published when a significant change is detected.
    
    Attributes:
        source_id: Identifier of the source image
        target_id: Identifier of the target image
        similarity_score: Similarity score
        change_magnitude: Magnitude of the change
        diff_regions: Regions with significant changes
    """
    
    source_id: Optional[UUID] = None
    target_id: Optional[UUID] = None
    similarity_score: float = 0.0
    change_magnitude: float = 0.0
    diff_regions: List[Dict[str, Any]] = field(default_factory=list)
