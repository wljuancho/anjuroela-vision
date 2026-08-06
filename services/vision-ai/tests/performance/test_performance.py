"""Performance: latency and throughput measurements with configurable thresholds.

Thresholds come from environment variables and default to lenient values so
the category passes on CI-class hardware:

- TEST_PERF_MAX_EVENT_LATENCY_MS     max average event publish latency (ms)
- TEST_PERF_MIN_EVENT_OPS_PER_SEC    min event publish throughput (ops/s)
- TEST_PERF_MAX_COMMAND_LATENCY_MS   max average command dispatch latency (ms)
- TEST_PERF_MAX_PIPELINE_LATENCY_MS  max average pipeline execute latency (ms)

Assertions report the observed and expected values on failure.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass

import inspect
import pytest

from app.pipelines.builder import PipelineBuilder
from app.pipelines.context import PipelineContext
from app.pipelines.manager import PipelineManager
from app.pipelines.registry import PipelineRegistry
from app.runtime.command_bus import CommandBus
from app.runtime.event_bus import EventBus

pytestmark = [pytest.mark.performance, pytest.mark.asyncio]


@dataclass
class PerfEvent:
    sequence: int


@dataclass
class PerfCommand:
    sequence: int


class FunctionStep:
    """Minimal step satisfying the PipelineStep protocol."""

    def __init__(self, name: str, fn) -> None:
        self.name = name
        self.fn = fn

    async def run(self, context: PipelineContext) -> None:
        result = self.fn(context)
        if inspect.isawaitable(result):
            return await result
        return result


def _env_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return float(raw)
    except ValueError:
        return default


class TestEventBusPerformance:
    async def test_event_publish_latency_and_throughput(self) -> None:
        operations = 100
        bus = EventBus()

        async def make_handler():
            async def handler(event: PerfEvent) -> None:
                return None

            return handler

        for _ in range(5):
            await bus.subscribe(PerfEvent, await make_handler())

        started = time.perf_counter()
        for index in range(operations):
            await bus.publish(PerfEvent(sequence=index))
        elapsed = time.perf_counter() - started

        max_latency_ms = _env_float("TEST_PERF_MAX_EVENT_LATENCY_MS", 100.0)
        min_ops_per_sec = _env_float("TEST_PERF_MIN_EVENT_OPS_PER_SEC", 100.0)

        avg_ms = elapsed / operations * 1000.0
        ops_per_sec = operations / elapsed

        assert avg_ms < max_latency_ms, (
            f"average publish latency {avg_ms:.3f}ms exceeded threshold {max_latency_ms}ms"
        )
        assert ops_per_sec >= min_ops_per_sec, (
            f"publish throughput {ops_per_sec:.0f} ops/s below threshold {min_ops_per_sec} ops/s"
        )
        assert len(bus.records) == operations


class TestCommandBusPerformance:
    async def test_command_dispatch_latency(self) -> None:
        operations = 100
        bus = CommandBus()

        async def handler(command: PerfCommand) -> int:
            return command.sequence + 1

        await bus.register(PerfCommand, handler)

        started = time.perf_counter()
        for index in range(operations):
            await bus.dispatch(PerfCommand(sequence=index))
        elapsed = time.perf_counter() - started

        max_latency_ms = _env_float("TEST_PERF_MAX_COMMAND_LATENCY_MS", 100.0)
        avg_ms = elapsed / operations * 1000.0

        assert avg_ms < max_latency_ms, (
            f"average dispatch latency {avg_ms:.3f}ms exceeded threshold {max_latency_ms}ms"
        )
        assert len(bus.records) == operations


class TestPipelinePerformance:
    async def test_pipeline_execute_latency(self) -> None:
        async def seed(context: PipelineContext) -> int:
            context.set("value", 1)
            return 1

        async def add_one(context: PipelineContext) -> int:
            return context.get("value", 0) + 1

        async def add_two(context: PipelineContext) -> int:
            return context.get("value", 0) + 2

        definition = (
            PipelineBuilder("perf-pipeline")
            .add_step(FunctionStep("seed", seed))
            .add_step(FunctionStep("add-one", add_one))
            .add_step(FunctionStep("add-two", add_two))
            .build()
        )

        registry = PipelineRegistry()
        registry.register(definition)
        manager = PipelineManager(registry)

        runs = 50
        started = time.perf_counter()
        for _ in range(runs):
            await manager.execute("perf-pipeline")
        elapsed = time.perf_counter() - started

        max_latency_ms = _env_float("TEST_PERF_MAX_PIPELINE_LATENCY_MS", 500.0)
        avg_ms = elapsed / runs * 1000.0

        assert avg_ms < max_latency_ms, (
            f"average pipeline latency {avg_ms:.3f}ms exceeded threshold {max_latency_ms}ms"
        )
