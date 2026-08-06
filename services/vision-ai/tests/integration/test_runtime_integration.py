"""Integration: DI container, engine registry, and buses composed with adapters.

Exercises the real in-process runtime components together: the container
wires abstractions to in-process adapters, an engine is registered in the
registry, events flow from the event bus into the command bus, and lifecycle
coordination runs over the whole registry.
"""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from app.runtime.command_bus import CommandBus
from app.runtime.container import Container
from app.runtime.engine_registry import EngineRegistry
from app.runtime.event_bus import EventBus
from app.runtime.lifecycle import LifecycleCoordinator
from shared.ports import (
    ComputeRuntimePort,
    LoggingPort,
    MessageBrokerPort,
    MetricsPort,
    StoragePort,
    TelemetryPort,
)
from tests.adapters import AdapterFactory

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]


@dataclass
class FrameReceived:
    frame_id: str


@dataclass
class AnalyzeFrame:
    frame_id: str


class FrameAnalyzerEngine:
    """A lifecycle-conformant engine consuming storage, logging, and telemetry."""

    def __init__(self, storage, logger, telemetry) -> None:
        self.storage = storage
        self.logger = logger
        self.telemetry = telemetry
        self.initialized = False
        self.started = False
        self.stopped = False
        self.analyses: list[str] = []

    async def initialize(self, config: dict) -> None:
        self.initialized = True

    async def start(self) -> None:
        self.started = True

    async def stop(self) -> None:
        self.stopped = True

    async def analyze(self, frame_id: str) -> str:
        span = self.telemetry.start_span("analyze", {"frame_id": frame_id})
        url = await self.storage.upload("frames", frame_id, b"frame-data", "image/jpeg")
        await self.storage.download("frames", frame_id)
        await self.logger.log("info", "analyzed", {"frame_id": frame_id})
        span.finish()
        self.analyses.append(frame_id)
        return url


class TestRuntimeCompositionIntegration:
    async def test_container_buses_registry_and_adapters_work_end_to_end(self) -> None:
        storage = AdapterFactory.create_storage()
        logger = AdapterFactory.create_logger()
        telemetry = AdapterFactory.create_telemetry()

        container = Container()
        container.register(StoragePort, lambda c: storage)
        container.register(LoggingPort, lambda c: logger)
        container.register(EngineRegistry, lambda c: EngineRegistry())
        container.register(EventBus, lambda c: EventBus())
        container.register(CommandBus, lambda c: CommandBus())

        registry = container.resolve(EngineRegistry)
        event_bus = container.resolve(EventBus)
        command_bus = container.resolve(CommandBus)

        engine = FrameAnalyzerEngine(
            container.resolve(StoragePort),
            container.resolve(LoggingPort),
            telemetry,
        )
        registry.register("inference", "frame-analyzer-1", engine)

        async def on_frame_received(event: FrameReceived) -> None:
            await command_bus.dispatch(AnalyzeFrame(frame_id=event.frame_id))

        async def on_analyze(command: AnalyzeFrame) -> str:
            return await engine.analyze(command.frame_id)

        await event_bus.subscribe(FrameReceived, on_frame_received)
        await command_bus.register(AnalyzeFrame, on_analyze)

        await event_bus.publish(FrameReceived(frame_id="f-001"))

        assert engine.analyses == ["f-001"]
        assert len(event_bus.records) == 1
        assert len(command_bus.records) == 1
        assert logger.records[0].message == "analyzed"
        assert storage.contains("frames", "f-001")
        assert telemetry.spans[0].finished

    async def test_lifecycle_coordinator_runs_over_composed_registry(self) -> None:
        storage = AdapterFactory.create_storage()
        logger = AdapterFactory.create_logger()

        container = Container()
        container.register(EngineRegistry, lambda c: EngineRegistry())
        registry = container.resolve(EngineRegistry)

        first = FrameAnalyzerEngine(storage, logger, AdapterFactory.create_telemetry())
        second = FrameAnalyzerEngine(storage, logger, AdapterFactory.create_telemetry())
        registry.register("detection", "detector-1", first)
        registry.register("tracking", "tracker-1", second)

        coordinator = LifecycleCoordinator(registry)

        start_result = await coordinator.start()
        assert start_result.success
        assert start_result.succeeded == 2
        assert first.started and second.started

        stop_result = await coordinator.stop()
        assert stop_result.success
        assert first.stopped and second.stopped

    async def test_adapters_satisfy_the_port_protocols(self) -> None:
        assert isinstance(AdapterFactory.create_storage(), StoragePort)
        assert isinstance(AdapterFactory.create_broker(), MessageBrokerPort)
        assert isinstance(AdapterFactory.create_logger(), LoggingPort)
        assert isinstance(AdapterFactory.create_telemetry(), TelemetryPort)
        assert isinstance(AdapterFactory.create_metrics(), MetricsPort)
        assert isinstance(AdapterFactory.create_compute_runtime(), ComputeRuntimePort)
