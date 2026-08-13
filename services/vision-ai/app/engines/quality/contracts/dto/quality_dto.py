"""Quality engine DTOs.

Data transfer objects for quality engine inputs and outputs.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ....shared.dto import EngineInput, EngineOutput


@dataclass(frozen=True)
class QualityInput(EngineInput):
    """Input data for quality operations.
    
    Attributes:
        image_data: Image data or path
        video_data: Video data or path
        assessment_type: Type of assessment (full, quick, custom)
        metrics: Specific metrics to compute
        region_of_interest: Optional region to assess
    """
    
    image_data: Optional[bytes] = None
    video_data: Optional[bytes] = None
    assessment_type: str = "full"
    metrics: List[str] = field(default_factory=list)
    region_of_interest: Optional[Dict[str, float]] = None


@dataclass(frozen=True)
class QualityOutput(EngineOutput):
    """Output data from quality operations.
    
    Attributes:
        overall_score: Overall quality score (0.0 to 1.0)
        metrics: Individual metric scores
        issues: Detected quality issues
        recommendations: Quality improvement recommendations
        is_acceptable: Whether quality is above threshold
    """
    
    overall_score: float = 0.0
    metrics: Dict[str, float] = field(default_factory=dict)
    issues: List[Dict[str, Any]] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    is_acceptable: bool = True


@dataclass(frozen=True)
class QualityIssue:
    """Represents a detected quality issue.
    
    Attributes:
        id: Unique identifier for this issue
        issue_type: Type of issue (blur, noise, exposure, etc.)
        severity: Issue severity (low, medium, high, critical)
        confidence: Confidence in the detection
        location: Optional location of the issue
        description: Human-readable description
    """
    
    id: UUID = field(default_factory=uuid4)
    issue_type: str = ""
    severity: str = "medium"
    confidence: float = 0.0
    location: Optional[Dict[str, float]] = None
    description: str = ""


@dataclass(frozen=True)
class QualityConfig:
    """Configuration for quality engine.
    
    Attributes:
        default_metrics: Default metrics to compute
        default_threshold: Default quality threshold
        thresholds: Per-metric thresholds
        enable_recommendations: Whether to generate recommendations
        max_issues: Maximum number of issues to report
    """
    
    default_metrics: List[str] = field(default_factory=lambda: ["blur", "noise", "exposure"])
    default_threshold: float = 0.5
    thresholds: Dict[str, float] = field(default_factory=dict)
    enable_recommendations: bool = True
    max_issues: int = 100
