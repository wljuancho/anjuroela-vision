"""Quality engine entities.

Domain entities for quality operations.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4


@dataclass
class QualityAssessment:
    """Represents a quality assessment result.
    
    Attributes:
        id: Unique identifier for this assessment
        assessment_type: Type of assessment performed
        overall_score: Overall quality score (0.0 to 1.0)
        metrics: Individual metric scores
        issues: Detected quality issues
        recommendations: Quality improvement recommendations
        is_acceptable: Whether quality is above threshold
        created_at: Timestamp when the assessment was performed
        metadata: Additional metadata
    """
    
    id: UUID = field(default_factory=uuid4)
    assessment_type: str = "full"
    overall_score: float = 0.0
    metrics: Dict[str, float] = field(default_factory=dict)
    issues: List[Dict[str, Any]] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    is_acceptable: bool = True
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class QualityIssueEntity:
    """Represents a quality issue.
    
    Attributes:
        id: Unique identifier for this issue
        assessment_id: Identifier of the parent assessment
        issue_type: Type of issue (blur, noise, exposure, etc.)
        severity: Issue severity (low, medium, high, critical)
        confidence: Confidence in the detection
        location: Optional location of the issue
        description: Human-readable description
        detected_at: Timestamp when the issue was detected
    """
    
    id: UUID = field(default_factory=uuid4)
    assessment_id: Optional[UUID] = None
    issue_type: str = ""
    severity: str = "medium"
    confidence: float = 0.0
    location: Optional[Dict[str, float]] = None
    description: str = ""
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class QualityThreshold:
    """Represents a quality threshold configuration.
    
    Attributes:
        id: Unique identifier for this threshold
        metric_name: Name of the metric
        threshold: Threshold value
        direction: Threshold direction (above, below)
        enabled: Whether this threshold is active
    """
    
    id: UUID = field(default_factory=uuid4)
    metric_name: str = ""
    threshold: float = 0.0
    direction: str = "below"
    enabled: bool = True
