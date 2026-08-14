"""Integration: composition root composed end-to-end and FastAPI DI plumbing.

Verifies the full runtime graph built by the composition root works
together (registry, lifecycle, pipeline manager with port adapters) and
that FastAPI can receive runtime services through dependency injection
from the root stored in ``app.state``. Also guards that ``app.main``
serves health and runs the real ``/analyze`` flow.
"""

from __future__ import annotations

import pytest
from fastapi import Depends, FastAPI
from starlette.testclient import TestClient

from config.settings import VisionAISettings

from app.api.dependencies import get_composition_root, get_pipeline_manager
from app.pipelines.builder import PipelineBuilder
from app.pipelines.context import PipelineContext
from app.pipelines.manager import PipelineManager
from app.runtime.composition import CompositionRoot, build_composition_root
from tests.adapters import AdapterFactory

pytestmark = pytest.mark.integration


class LifecycleStubEngine:
    """Lifecycle-conformant engine used only to exercise the composed root."""

    def __init__(self) -> None:
        self.initialized = False
        self.started = False
        self.stopped = False

    async def initialize(self, config: dict) -> None:
        self.initialized = True

    async def start(self) -> None:
        self.started = True

    async def stop(self) -> None:
        self.stopped = True


class StoreFrameStep:
    """A pipeline step persisting a frame through the storage adapter."""

    name = "store-frame"

    def __init__(self, storage) -> None:
        self.storage = storage

    async def run(self, context: PipelineContext) -> str:
        frame_id = context.get("frame_id", "default")
        return await self.storage.upload("frames", frame_id, b"data", "image/jpeg")


class NoOpStep:
    name = "noop"

    async def run(self, context: PipelineContext) -> str:
        return "ok"


class TestComposedRootIntegration:
    @pytest.mark.asyncio
    async def test_lifecycle_and_pipeline_run_through_the_root(self, test_settings) -> None:
        root = build_composition_root(settings=test_settings)
        storage = AdapterFactory.create_storage()

        engine = LifecycleStubEngine()
        root.register_engine("detection", "detector-1", engine)

        start = await root.lifecycle.start()
        assert start.success and start.succeeded == 2
        assert engine.started

        definition = PipelineBuilder("ingest").add_step(StoreFrameStep(storage)).build()
        root.register_pipeline(definition)
        result = await root.pipeline_manager.execute("ingest")

        assert result.pipeline_name == "ingest"
        assert [name for name, _ in result.step_results] == ["store-frame"]
        assert await storage.download("frames", "default") == b"data"

        stop = await root.lifecycle.stop()
        assert stop.success
        assert engine.stopped


class TestFastAPIDependencyInjection:
    def test_route_receives_pipeline_manager_and_root_via_di(self, test_settings) -> None:
        root = build_composition_root(settings=test_settings)
        root.register_pipeline(PipelineBuilder("di-smoke").add_step(NoOpStep()).build())

        app = FastAPI()

        @app.get("/pipeline-status")
        def pipeline_status(manager: PipelineManager = Depends(get_pipeline_manager)) -> str:
            return manager.status("di-smoke").value

        @app.get("/root-match")
        def root_match(current: CompositionRoot = Depends(get_composition_root)) -> bool:
            return current is root

        app.state.composition_root = root

        with TestClient(app) as client:
            assert client.get("/pipeline-status").json() == "idle"
            assert client.get("/root-match").json() is True

    def test_app_main_serves_health_and_runs_analyze_endpoint(self) -> None:
        from app.main import app

        with TestClient(app) as client:
            health = client.get("/")
            assert health.status_code == 200
            assert health.json()["status"] == "healthy"

            response = client.post(
                "/analyze",
                json={"video_url": "https://example.test/video.mp4"},
            )
            assert response.status_code == 200
            body = response.json()
            assert body["status"] == "completed"
            assert body["video_url"] == "https://example.test/video.mp4"
            assert body["pipeline"] == "analyze"
            assert body["session_id"]
            assert body["total_detections"] == 0

            assert app.state.composition_root is not None
            assert app.state.dependency_provider is not None
