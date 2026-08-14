"""Unit tests for the analyze pipeline steps (ingest -> detect -> finalize)."""

from __future__ import annotations

import pytest

from app.core.domain.entities.session import SessionStatus
from app.engines.detection.headless import HeadlessDetectionEngine
from app.pipelines.builder import PipelineBuilder
from app.pipelines.exceptions import PipelineRunError
from app.pipelines.manager import PipelineManager
from app.pipelines.registry import PipelineRegistry
from app.pipelines.steps import DetectionStep, IngestStep, SessionFinalizeStep

pytestmark = pytest.mark.unit


@pytest.fixture
def pipeline_manager() -> PipelineManager:
    registry = PipelineRegistry()
    registry.register(
        PipelineBuilder("analyze")
        .add_step(IngestStep())
        .add_step(DetectionStep(HeadlessDetectionEngine()))
        .add_step(SessionFinalizeStep("analyze"))
        .build()
    )
    return PipelineManager(registry)


@pytest.mark.asyncio
async def test_analyze_pipeline_runs_full_flow(pipeline_manager) -> None:
    result = await pipeline_manager.execute(
        "analyze",
        seed={
            "video_url": "https://example.test/v.mp4",
            "config": {"confidence_threshold": 0.6},
        },
    )

    assert [name for name, _ in result.step_results] == ["ingest", "detect", "finalize"]

    session = dict(result.step_results)["finalize"]
    assert session.status is SessionStatus.COMPLETED
    assert session.id == result.correlation_id
    assert session.video_metadata["video_url"] == "https://example.test/v.mp4"
    assert session.video_metadata["pipeline_name"] == "analyze"
    assert session.video_metadata["correlation_id"] == result.correlation_id
    assert session.video_metadata["total_detections"] == 0
    assert session.video_metadata["model_version"] == "headless-0"


@pytest.mark.asyncio
async def test_analyze_pipeline_rejects_missing_video_url(pipeline_manager) -> None:
    with pytest.raises(PipelineRunError) as excinfo:
        await pipeline_manager.execute("analyze")
    assert excinfo.value.step_name == "ingest"


@pytest.mark.asyncio
async def test_analyze_pipeline_rejects_blank_video_url(pipeline_manager) -> None:
    with pytest.raises(PipelineRunError) as excinfo:
        await pipeline_manager.execute("analyze", seed={"video_url": "   "})
    assert excinfo.value.step_name == "ingest"
