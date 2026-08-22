"""Explicit authorization boundary for training evidence."""

from typing import List, Optional
from uuid import UUID

from app.engines.shared.vision_dto import (
    SupervisorDecision,
    TrainingEvidence,
    VisualEvidence,
)


class TrainingEvidenceAuthorizationError(ValueError):
    """Raised when evidence is not explicitly authorized by an actor."""


class TrainingEvidenceService:
    """Create evidence only through an explicit, traceable action."""

    def select(
        self,
        *,
        actor_id: str,
        prediction_id: UUID,
        evidence: List[VisualEvidence],
        decision: Optional[SupervisorDecision] = None,
        explicit_selection: bool = False,
    ) -> TrainingEvidence:
        """Create pending evidence without changing prediction or decision."""
        if not explicit_selection:
            raise TrainingEvidenceAuthorizationError(
                "Training evidence requires explicit selection"
            )
        if not actor_id.strip():
            raise TrainingEvidenceAuthorizationError(
                "Training evidence requires an authorized actor"
            )
        if not evidence:
            raise TrainingEvidenceAuthorizationError(
                "Training evidence requires at least one evidence item"
            )
        if decision is not None and decision.prediction_id != prediction_id:
            raise TrainingEvidenceAuthorizationError(
                "Decision must reference the selected prediction"
            )
        return TrainingEvidence(
            prediction_id=prediction_id,
            selected_by=actor_id,
            decision_id=decision.decision_id if decision else None,
            evidence=evidence,
        )