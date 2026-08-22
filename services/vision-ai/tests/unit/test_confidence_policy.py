"""Unit tests for model-independent recognition confidence policy."""

import pytest

from app.engines.shared.confidence_policy import ConfidencePolicy
from app.engines.shared.vision_dto import IdentificationState, RecognitionCandidate

pytestmark = pytest.mark.unit


def candidate(score: float, confidence: float = 0.95) -> RecognitionCandidate:
    return RecognitionCandidate(reference_id="COCA-COLA", score=score, confidence=confidence)


def test_high_score_and_confidence_is_confirmed() -> None:
    assert ConfidencePolicy().classify([candidate(0.95)]) is IdentificationState.CONFIRMED


def test_close_top_two_candidates_are_unconfirmed() -> None:
    assert ConfidencePolicy().classify([candidate(0.48), candidate(0.44)]) is IdentificationState.UNCONFIRMED


def test_candidate_below_a_configured_gate_is_low_confidence() -> None:
    assert ConfidencePolicy().classify([candidate(0.39)]) is IdentificationState.LOW_CONFIDENCE


def test_no_candidates_is_unknown() -> None:
    assert ConfidencePolicy().classify([]) is IdentificationState.UNKNOWN
