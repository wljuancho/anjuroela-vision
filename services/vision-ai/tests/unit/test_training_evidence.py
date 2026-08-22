"""Unit tests for explicit training evidence authorization."""

from uuid import uuid4

import pytest

from app.application.services.training_evidence import (
    TrainingEvidenceAuthorizationError,
    TrainingEvidenceService,
)
from app.engines.shared.vision_dto import (
    EvidenceSource,
    SupervisorDecision,
    VisualEvidence,
)

pytestmark = pytest.mark.unit


def test_evidence_requires_explicit_selection_and_preserves_links() -> None:
    prediction_id = uuid4()
    decision = SupervisorDecision(prediction_id=prediction_id, actor_id="supervisor-1")
    evidence = [VisualEvidence(source=EvidenceSource.OBSERVATION)]

    result = TrainingEvidenceService().select(
        actor_id="admin-1",
        prediction_id=prediction_id,
        evidence=evidence,
        decision=decision,
        explicit_selection=True,
    )

    assert result.prediction_id == prediction_id
    assert result.decision_id == decision.decision_id
    assert result.selected_by == "admin-1"
    assert result.evidence == evidence


def test_certificate_or_correction_cannot_create_evidence_implicitly() -> None:
    with pytest.raises(TrainingEvidenceAuthorizationError):
        TrainingEvidenceService().select(
            actor_id="admin-1",
            prediction_id=uuid4(),
            evidence=[VisualEvidence(source=EvidenceSource.SUPERVISOR)],
        )


def test_evidence_rejects_decision_for_another_prediction() -> None:
    with pytest.raises(TrainingEvidenceAuthorizationError):
        TrainingEvidenceService().select(
            actor_id="admin-1",
            prediction_id=uuid4(),
            evidence=[VisualEvidence(source=EvidenceSource.OBSERVATION)],
            decision=SupervisorDecision(prediction_id=uuid4(), actor_id="supervisor-1"),
            explicit_selection=True,
        )