"""Unit tests for the synchronous AnalyzeVideoUseCaseImpl bridge."""

from __future__ import annotations

import pytest

from app.application.dto import AnalyzeVideoRequest
from app.application.use_cases.analyze_video import AnalyzeVideoUseCaseImpl
from app.application.use_cases.interfaces import AnalyzeVideoUseCase
from app.core.domain.entities.session import SessionStatus
from app.engines.detection.headless import HeadlessDetectionEngine
from app.pipelines.builder import PipelineBuilder
from app.pipelines.manager import PipelineManager
from app.pipelines.registry import PipelineRegistry
from app.pipelines.steps import DetectionStep, IngestStep, SessionFinalizeStep
from shared.result import Error, Ok

pytestmark = pytest.mark.unit


@pytest.fixture
def use_case() -> AnalyzeVideoUseCaseImpl:
    registry = PipelineRegistry()
    registry.register(
        PipelineBuilder("analyze")
        .add_step(IngestStep())
        .add_step(DetectionStep(HeadlessDetectionEngine()))
        .add_step(SessionFinalizeStep("analyze"))
        .build()
    )
    return AnalyzeVideoUseCaseImpl(PipelineManager(registry))


def test_use_case_satisfies_the_protocol(use_case) -> None:
    assert isinstance(use_case, AnalyzeVideoUseCase)


def test_execute_returns_completed_session(use_case) -> None:
    result = use_case.execute(AnalyzeVideoRequest(video_url="https://example.test/v.mp4"))

    assert isinstance(result, Ok)
    session = result.value
    assert session.status is SessionStatus.COMPLETED
    assert session.video_metadata["video_url"] == "https://example.test/v.mp4"
    assert session.video_metadata["pipeline_name"] == "analyze"
    assert session.video_metadata["total_detections"] == 0
    assert session.video_metadata["duration_ms"] is not None


def test_execute_returns_error_for_missing_video_url(use_case) -> None:
    result = use_case.execute(AnalyzeVideoRequest(video_url=""))

    assert isinstance(result, Error)
    assert result.error.error_code == "VALIDATION_ERROR"
    assert "video_url" in result.error.details.get("field_errors", {})


def test_execute_runs_twice_with_fresh_sessions(use_case) -> None:
    first = use_case.execute(AnalyzeVideoRequest(video_url="https://example.test/v.mp4"))
    second = use_case.execute(AnalyzeVideoRequest(video_url="https://example.test/v.mp4"))

    assert isinstance(first, Ok)
    assert isinstance(second, Ok)
    assert first.value.id != second.value.id
