"""Technology-neutral DTOs shared by the future vision pipeline."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from .dto import EngineOutput, FrameReference


class PhysicalObjectType(str, Enum):
    """Physical packaging concepts independent from catalog references."""

    PACA = "PACA"
    UNIDAD = "UNIDAD"
    PACA_INCOMPLETA = "PACA_INCOMPLETA"


class IdentificationState(str, Enum):
    """Honest states for catalog identification."""

    CONFIRMED = "CONFIRMED"
    UNCONFIRMED = "UNCONFIRMED"
    UNKNOWN = "UNKNOWN"
    LOW_CONFIDENCE = "LOW_CONFIDENCE"


class EvidenceSource(str, Enum):
    """Origin of evidence attached to a visual result."""

    OBSERVATION = "OBSERVATION"
    ESTIMATION = "ESTIMATION"
    SUPERVISOR = "SUPERVISOR"


class EvidenceReviewState(str, Enum):
    """Review state for explicitly selected training evidence."""

    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


@dataclass(frozen=True)
class RecognitionCandidate:
    """A ranked catalog candidate for one visual observation."""

    reference_id: str
    score: float = 0.0
    confidence: float = 0.0
    evidence: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class VisualEvidence:
    """Traceable evidence supporting an observation or estimate."""

    source: EvidenceSource
    frame_references: List[FrameReference] = field(default_factory=list)
    description: str = ""


@dataclass(frozen=True)
class VisualObservation:
    """A temporal physical entity used by application-level counting."""

    physical_type: PhysicalObjectType
    entity_id: UUID = field(default_factory=uuid4)
    reference_id: Optional[str] = None
    track_id: Optional[UUID] = None
    frame_numbers: List[int] = field(default_factory=list)
    zone_ids: List[str] = field(default_factory=list)
    confidence: float = 0.0
    evidence: List[VisualEvidence] = field(default_factory=list)
    is_estimate: bool = False
    counted: bool = False
    contained_entity_ids: List[UUID] = field(default_factory=list)


@dataclass(frozen=True)
class AIPrediction:
    """Temporary AI result, kept separate from supervisor decisions."""

    observations: List[VisualObservation] = field(default_factory=list)
    candidates: Dict[UUID, List[RecognitionCandidate]] = field(default_factory=dict)
    identification_states: Dict[UUID, IdentificationState] = field(default_factory=dict)
    estimated_values: Dict[UUID, float] = field(default_factory=dict)
    model_version: Optional[str] = None


@dataclass(frozen=True)
class SupervisorDecision:
    """Human decision linked to, but immutable over, an AI prediction."""

    prediction_id: UUID
    actor_id: str
    values: Dict[str, Any] = field(default_factory=dict)
    decision_id: UUID = field(default_factory=uuid4)


@dataclass(frozen=True)
class TrainingEvidence:
    """Explicitly selected evidence for a later, governed training workflow."""

    prediction_id: UUID
    selected_by: str
    decision_id: Optional[UUID] = None
    review_state: EvidenceReviewState = EvidenceReviewState.PENDING
    evidence: List[VisualEvidence] = field(default_factory=list)
    evidence_id: UUID = field(default_factory=uuid4)


@dataclass(frozen=True)
class VisualCount:
    """A visual count with provenance and duplicate suppression state."""

    physical_type: PhysicalObjectType
    quantity: int
    reference_id: Optional[str] = None
    source_entity_ids: List[UUID] = field(default_factory=list)
    suppressed_entity_ids: List[UUID] = field(default_factory=list)


@dataclass(frozen=True)
class VisualCountResult:
    """Visual counts only; commercial conversion is outside this DTO."""

    counts: List[VisualCount] = field(default_factory=list)
    duplicate_entity_ids: List[UUID] = field(default_factory=list)
    duplicate_track_ids: List[UUID] = field(default_factory=list)


@dataclass(frozen=True)
class TemporaryAIResult(EngineOutput):
    """Engine output carrying an auditable temporary AI prediction."""

    prediction: AIPrediction = field(default_factory=AIPrediction)
    visual_counts: VisualCountResult = field(default_factory=VisualCountResult)
