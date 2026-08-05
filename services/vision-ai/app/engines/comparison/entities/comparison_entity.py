"""Comparison engine entities.

Domain entities for comparison operations.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4


@dataclass
class ComparisonResult:
    """Represents a comparison result.
    
    Attributes:
        id: Unique identifier for this comparison result
        source_id: Identifier of the source image
        target_id: Identifier of the target image
        similarity_score: Overall similarity score (0.0 to 1.0)
        diff_regions: List of regions with significant differences
        metrics: Detailed metric values
        changes_detected: Whether significant changes were detected
        created_at: Timestamp when the comparison was performed
        metadata: Additional metadata about the comparison
    """
    
    id: UUID = field(default_factory=uuid4)
    source_id: Optional[UUID] = None
    target_id: Optional[UUID] = None
    similarity_score: float = 0.0
    diff_regions: List[Dict[str, Any]] = field(default_factory=list)
    metrics: Dict[str, float] = field(default_factory=dict)
    changes_detected: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DiffRegionEntity:
    """Represents a region with significant differences.
    
    Attributes:
        id: Unique identifier for this region
        comparison_id: Identifier of the parent comparison
        bounding_box: Bounding box [x, y, width, height]
        change_type: Type of change (addition, removal, modification)
        confidence: Confidence in the change detection
        area: Area of the region in pixels
        features: Extracted features of the region
    """
    
    id: UUID = field(default_factory=uuid4)
    comparison_id: Optional[UUID] = None
    bounding_box: List[float] = field(default_factory=list)
    change_type: str = "modification"
    confidence: float = 0.0
    area: float = 0.0
    features: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ComparisonSession:
    """Represents a comparison session with history.
    
    Attributes:
        id: Unique identifier for this session
        name: Human-readable session name
        comparisons: List of comparison results in this session
        threshold: Similarity threshold for this session
        created_at: Timestamp when the session was created
        updated_at: Timestamp when the session was last updated
    """
    
    id: UUID = field(default_factory=uuid4)
    name: str = ""
    comparisons: List[ComparisonResult] = field(default_factory=list)
    threshold: float = 0.8
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
