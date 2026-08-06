"""Integration: pipelines registered in the registry and executed via the manager.

In-process adapters substitute the external boundaries (object storage,
logging) so the full pipeline flow runs headless with real components.
"""

from __future__ import annotations

import pytest

from app.pipelines.builder import PipelineBuilder
from app.pipelines.context import PipelineContext
from app.pipelines.exceptions import PipelineRunError
from app.pipelines.manager import PipelineManager
from app.pipelines.registry import PipelineRegistry
from tests.adapters import AdapterFactory

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]


class StoreFrameStep:
    """A pipeline step persisting a frame through the storage adapter."""

    name = "store-frame"

    def __init__(self, storage, bucket: str = "frames") -> None:
        self.storage = storage
        self.bucket = bucket

    async def run(self, context: PipelineContext) -> str:
        frame_id = context.get("frame_id", "default")
        url = await self.storage.upload(self.bucket, frame_id, b"raw-bytes", "image/jpeg")
        context.set("frame_url", url)
        return url


class LogResultStep:
    """A pipeline step writing a structured log through the logging adapter."""

    name = "log-result"

    def __init__(self, logger) -> None:
        self.logger = logger

    async def run(self, context: PipelineContext) -> None:
        await self.logger.log(
            "info",
            "pipeline finished",
            {"correlation_id": context.correlation_id},
        )


class TestPipelineExecutionIntegration:
    async def test_pipeline_runs_through_manager_with_adapter_boundaries(self) -> None:
        storage = AdapterFactory.create_storage()
        logger = AdapterFactory.create_logger()

        definition = (
            PipelineBuilder("ingest-and-log")
            .add_step(StoreFrameStep(storage))
            .add_step(LogResultStep(logger))
            .build()
        )

        registry = PipelineRegistry()
        registry.register(definition)
        manager = PipelineManager(registry)

        result = await manager.execute("ingest-and-log")

        assert result.pipeline_name == "ingest-and-log"
        assert result.correlation_id
        assert result.duration_ms >= 0
        assert [name for name, _ in result.step_results] == ["store-frame", "log-result"]
        assert await storage.download("frames", "default") == b"raw-bytes"
        assert len(logger.records) == 1
        assert logger.records[0].message == "pipeline finished"

    async def test_failing_step_aborts_run_with_typed_error(self) -> None:
        logger = AdapterFactory.create_logger()

        class FailingStep:
            name = "fail"

            async def run(self, context: PipelineContext) -> None:
                raise RuntimeError("backend boom")

        definition = (
            PipelineBuilder("failing")
            .add_step(FailingStep())
            .add_step(LogResultStep(logger))
            .build()
        )

        registry = PipelineRegistry()
        registry.register(definition)
        manager = PipelineManager(registry)

        with pytest.raises(PipelineRunError) as excinfo:
            await manager.execute("failing")

        assert excinfo.value.step_name == "fail"
        assert "backend boom" in str(excinfo.value.__cause__)
        assert logger.records == []
