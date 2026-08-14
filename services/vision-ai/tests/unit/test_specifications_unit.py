"""Unit tests for the specification pattern.

Covers only the real behavior supported by the current classes in
``app.core.domain.patterns.specifications``: single-level composition with
``&``, ``|`` and ``~``, the composite dataclasses, the non-instantiable
``Specification`` protocol, the ``runtime_checkable`` domain protocols, and
evaluation against the real domain entities (Detection, Frame, Session).

Nested composition (e.g. ``(a & b) | ~c``) is intentionally NOT covered:
the composite dataclasses do not expose the operator protocol, so it is not
part of the current design.
"""

from __future__ import annotations

import dataclasses

import pytest

from app.core.domain.entities.detection import Detection
from app.core.domain.entities.frame import Frame
from app.core.domain.entities.session import Session, SessionStatus
from app.core.domain.patterns.specifications import (
    AndSpecification,
    DetectionSpecification,
    FrameSpecification,
    NotSpecification,
    OrSpecification,
    SessionSpecification,
    Specification,
)

pytestmark = pytest.mark.unit


class ConfidenceAbove(Specification[Detection]):
    """Detection specification: confidence is at or above a threshold."""

    def __init__(self, threshold: float) -> None:
        self._threshold = threshold

    def is_satisfied_by(self, candidate: Detection) -> bool:
        return candidate.confidence >= self._threshold


class HighResolutionFrame(Specification[Frame]):
    """Frame specification: full-HD resolution or higher."""

    def is_satisfied_by(self, candidate: Frame) -> bool:
        return candidate.width >= 1920 and candidate.height >= 1080


class ActiveSession(Specification[Session]):
    """Session specification: session is pending or in progress."""

    def is_satisfied_by(self, candidate: Session) -> bool:
        return candidate.is_active


class TestSpecificationProtocol:
    def test_specification_base_is_a_protocol_and_not_instantiable(self) -> None:
        with pytest.raises(TypeError):
            Specification()

    def test_isinstance_against_base_protocol_requires_runtime_checkable(self) -> None:
        spec = ConfidenceAbove(0.5)
        with pytest.raises(TypeError):
            isinstance(spec, Specification)

    def test_and_operator_returns_an_and_specification(self) -> None:
        combined = ConfidenceAbove(0.5) & ConfidenceAbove(0.8)
        assert isinstance(combined, AndSpecification)

    def test_or_operator_returns_an_or_specification(self) -> None:
        combined = ConfidenceAbove(0.5) | ConfidenceAbove(0.8)
        assert isinstance(combined, OrSpecification)

    def test_invert_operator_returns_a_not_specification(self) -> None:
        negated = ~ConfidenceAbove(0.5)
        assert isinstance(negated, NotSpecification)


class TestCompositeLogic:
    def test_and_is_satisfied_only_when_both_specs_match(self) -> None:
        spec = ConfidenceAbove(0.5) & ConfidenceAbove(0.8)
        assert spec.is_satisfied_by(Detection(confidence=0.9)) is True
        assert spec.is_satisfied_by(Detection(confidence=0.7)) is False

    def test_or_is_satisfied_when_at_least_one_spec_matches(self) -> None:
        spec = ConfidenceAbove(0.5) | ConfidenceAbove(0.8)
        assert spec.is_satisfied_by(Detection(confidence=0.7)) is True
        assert spec.is_satisfied_by(Detection(confidence=0.3)) is False

    def test_not_negates_the_inner_spec(self) -> None:
        spec = ~ConfidenceAbove(0.5)
        assert spec.is_satisfied_by(Detection(confidence=0.3)) is True
        assert spec.is_satisfied_by(Detection(confidence=0.7)) is False

    def test_composite_specs_are_frozen_dataclasses(self) -> None:
        and_spec = AndSpecification(left=ConfidenceAbove(0.5), right=ConfidenceAbove(0.8))
        or_spec = OrSpecification(left=ConfidenceAbove(0.5), right=ConfidenceAbove(0.8))
        not_spec = NotSpecification(spec=ConfidenceAbove(0.5))

        for composite, combined, field in (
            (AndSpecification, and_spec, "left"),
            (OrSpecification, or_spec, "right"),
            (NotSpecification, not_spec, "spec"),
        ):
            assert dataclasses.is_dataclass(composite)
            with pytest.raises(dataclasses.FrozenInstanceError):
                setattr(combined, field, ConfidenceAbove(0.1))


class TestDomainSpecificationProtocols:
    def test_concrete_detection_spec_satisfies_detection_protocol(self) -> None:
        assert isinstance(ConfidenceAbove(0.5), DetectionSpecification)

    def test_concrete_frame_spec_satisfies_frame_protocol(self) -> None:
        assert isinstance(HighResolutionFrame(), FrameSpecification)

    def test_concrete_session_spec_satisfies_session_protocol(self) -> None:
        assert isinstance(ActiveSession(), SessionSpecification)

    def test_plain_entities_are_not_specifications(self) -> None:
        assert isinstance(Detection(), DetectionSpecification) is False
        assert isinstance(Frame(), FrameSpecification) is False
        assert isinstance(Session(), SessionSpecification) is False


class TestSpecsAgainstRealEntities:
    def test_detection_spec_filters_by_confidence(self) -> None:
        spec = ConfidenceAbove(0.5)
        assert spec.is_satisfied_by(Detection(label="person", confidence=0.9)) is True
        assert spec.is_satisfied_by(Detection(label="person", confidence=0.1)) is False

    def test_frame_spec_filters_by_resolution(self) -> None:
        spec = HighResolutionFrame()
        assert spec.is_satisfied_by(Frame(width=1920, height=1080)) is True
        assert spec.is_satisfied_by(Frame(width=640, height=480)) is False

    def test_session_spec_filters_active_sessions(self) -> None:
        spec = ActiveSession()
        assert spec.is_satisfied_by(Session(status=SessionStatus.PENDING)) is True
        assert spec.is_satisfied_by(Session(status=SessionStatus.PROCESSING)) is True
        assert spec.is_satisfied_by(Session(status=SessionStatus.COMPLETED)) is False
