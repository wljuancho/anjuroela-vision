"""Micro-benchmarks for runtime hot paths using pytest-benchmark.

These tests record latency statistics (including percentiles) without
imposing threshold assertions; they are excluded from the default run and
selected explicitly with ``pytest -m benchmark``.
"""

from __future__ import annotations

import asyncio
import inspect

import pytest

from app.pipelines.builder import PipelineBuilder
from app.pipelines.context import PipelineContext
from app.pipelines.manager import PipelineManager
from app.pipelines.registry import PipelineRegistry
from app.runtime.command_bus import CommandBus
from app.runtime.container import Container
from app.runtime.event_bus import EventBus

pytestmark = pytest.mark.benchmark


class BenchEvent:
    def __init__(self, sequence: int) -> None:
        self.sequence = sequence


class BenchCommand:
    def __init__(self, sequence: int) -> None:
        self.sequence = sequence


class FunctionStep:
    """Minimal step satisfying the PipelineStep protocol."""

    def __init__(self, name: str, fn) -> None:
        self.name = name
        self.fn = fn

    async def run(self, context: PipelineContext):
        result = self.fn(context)
        if inspect.isawaitable(result):
            return await result
        return result


class TestRuntimeBenchmarks:
    def test_container_resolve_benchmark(self, benchmark) -> None:
        def worker() -> int:
            abstractions = [type(f"Abstraction{index}", (), {}) for index in range(50)]
            container = Container()
            for abstraction in abstractions:
                container.register(abstraction, lambda c: {"resolved": True})
            for abstraction in abstractions:
                container.resolve(abstraction)
            return len(abstractions)

        resolved = benchmark(worker)
        assert resolved == 50

    def test_event_publish_benchmark(self, benchmark) -> None:
        async def worker() -> int:
            bus = EventBus()
            hits = 0

            async def handler(event: BenchEvent) -> None:
                nonlocal hits
                hits += 1

            await bus.subscribe(BenchEvent, handler)
            for _ in range(200):
                await bus.publish(BenchEvent(sequence=1))
            return hits

        delivered = benchmark(lambda: asyncio.run(worker()))
        assert delivered == 200

    def test_command_dispatch_benchmark(self, benchmark) -> None:
        async def worker() -> int:
            bus = CommandBus()
            total = 0

            async def handler(command: BenchCommand) -> int:
                return command.sequence + 1

            await bus.register(BenchCommand, handler)
            for _ in range(200):
                total += await bus.dispatch(BenchCommand(sequence=1))
            return total

        dispatched = benchmark(lambda: asyncio.run(worker()))
        assert dispatched == 400

    def test_pipeline_execute_benchmark(self, benchmark) -> None:
        definition = (
            PipelineBuilder("bench-pipeline")
            .add_step(FunctionStep("a", lambda ctx: 1))
            .add_step(FunctionStep("b", lambda ctx: 2))
            .add_step(FunctionStep("c", lambda ctx: 3))
            .build()
        )

        registry = PipelineRegistry()
        registry.register(definition)
        manager = PipelineManager(registry)

        async def worker() -> int:
            result = await manager.execute("bench-pipeline")
            return len(result.step_results)

        executed = benchmark(lambda: asyncio.run(worker()))
        assert executed == 3
