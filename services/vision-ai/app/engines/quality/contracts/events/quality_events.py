"""Quality engine events.

Events published by the quality engine to notify about
quality assessments and issues.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID

from ....shared.events import EngineEvent, ProcessingStarted, ProcessingCompleted


@dataclass(frozen=True)
class QualityAssessmentStarted(ProcessingStarted):
    """Event published when quality assessment starts.
    
    Attributes:
        assessment_id: Assessment identifier
        assessment_type: Type of assessment
        metrics: Metrics being computed
    """
    
    assessment_id: str = ""
    assessment_type: str = "full"
    metrics: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class QualityAssessmentCompleted(ProcessingCompleted):
    """Event published when quality assessment completes.
    
    Attributes:
        assessment_id: Assessment identifier
        overall_score: Overall quality score
        is_acceptable: Whether quality is acceptable
        num_issues: Number of issues detected
    """
    
    assessment_id: str = ""
    overall_score: float = 0.0
    is_acceptable: bool = True
    num_issues: int = 0


@dataclass(frozen=True)
class QualityWarningRaised(EngineEvent):
    """Event published when a quality warning is raised.
    
    Attributes:
        assessment_id: Assessment identifier
        issue_type: Type of quality issue
        severity: Issue severity
        confidence: Confidence in the detection
        message: Warning message
    """
    
    assessment_id: str = ""
    issue_type: str = ""
    severity: str = "medium"
    confidence: float = 0.0
    message: str = ""


@dataclass(frozen=True)
class QualityThresholdExceeded(EngineEvent):
    """Event published when quality exceeds threshold.
    
    Attributes:
        assessment_id: Assessment identifier
        metric: Metric that exceeded threshold
        value: Actual value
        threshold: Threshold that was exceeded
        direction: Whether threshold was exceeded above or below
    """
    
    assessment_id: str = ""
    metric: str = ""
    value: float = 0.0
    threshold: float = 0.0
    direction: str = "below"


@dataclass(frozen=True)
class QualityFailed(EngineEvent):
    """Event published when quality assessment fails.
    
    Attributes:
        assessment_id: Assessment identifier
        error_code: Error code identifier
        error_message: Human-readable error message
        recoverable: Whether the error is recoverable
    """
    
    assessment_id: str = ""
    error_code: str = ""
    error_message: str = ""
    recoverable: bool = False
