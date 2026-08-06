"""Stress: concurrent asyncio load against the in-process buses and pipeline manager.

Load and stability parameters are environment-configurable:

- TEST_STRESS_TASKS              number of concurrent producer tasks
- TEST_STRESS_OPS_PER_TASK       operations each task performs
- TEST_STRESS_DURATION_SECONDS   wall-clock duration of the continuous-load test
- TEST_STRESS_FAILURE_RATE       fraction of operations that fail (default 0)
- TEST_STRESS_MAX_ERROR_RATE     maximum tolerated error rate (default 0)

The category is excluded from the default run and selected explicitly with
``pytest -m stress``.
"""

from __future__ import annotations

import asyncio
import inspect
import os
import random
from dataclasses import dataclass

import pytest

from app.pipelines.builder import PipelineBuilder
from app.pipelines.context import PipelineContext
from app.pipelines.manager import PipelineManager
from app.pipelines.registry import PipelineRegistry
from app.runtime.command_bus import CommandBus
from app.runtime.event_bus import EventBus

pytestmark = [pytest.mark.stress, pytest.mark.asyncio]


@dataclass
class StressEvent:
    sequence: int


@dataclass
class StressCommand:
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


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return float(raw)
    except ValueError:
        return default


class TestConcurrentEventPublishStress:
    async def test_concurrent_publishing_error_rate_within_bounds(self) -> None:
        tasks = _env_int("TEST_STRESS_TASKS", 25)
        ops = _env_int("TEST_STRESS_OPS_PER_TASK", 20)
        fail_rate = _env_float("TEST_STRESS_FAILURE_RATE", 0.0)
        max_error_rate = _env_float("TEST_STRESS_MAX_ERROR_RATE", 0.0)

        bus = EventBus()
        delivered = 0
        errors = 0
        lock = asyncio.Lock()

        async def make_handler():
            async def handler(event: StressEvent) -> None:
                nonlocal delivered, errors
                async with lock:
                    if random.random() < fail_rate:
                        errors += 1
                        raise RuntimeError("injected stress failure")
                    delivered += 1

            return handler

        for _ in range(5):
            await bus.subscribe(StressEvent, await make_handler())

        async def producer() -> None:
            for _ in range(ops):
                await bus.publish(StressEvent(sequence=0))

        results = await asyncio.gather(*(producer() for _ in range(tasks)), return_exceptions=True)
        propagated = [result for result in results if isinstance(result, BaseException)]

        total = tasks * ops
        expected_deliveries = total * 5
        error_rate = errors / expected_deliveries if expected_deliveries else 0.0

        assert propagated == []
        assert delivered + errors == expected_deliveries
        assert error_rate <= max_error_rate, (
            f"event stress error rate {error_rate:.3f} exceeded allowed {max_error_rate}"
        )


class TestConcurrentCommandDispatchStress:
    async def test_concurrent_dispatch_handles_all_commands(self) -> None:
        tasks = _env_int("TEST_STRESS_TASKS", 25)
        ops = _env_int("TEST_STRESS_OPS_PER_TASK", 20)

        bus = CommandBus()
        processed = 0

        async def handler(command: StressCommand) -> int:
            nonlocal processed
            processed += 1
            return command.sequence + 1

        await bus.register(StressCommand, handler)

        async def dispatcher(worker_id: int) -> int:
            total = 0
            for _ in range(ops):
                total += await bus.dispatch(StressCommand(sequence=worker_id))
            return total

        results = await asyncio.gather(*(dispatcher(index) for index in range(tasks)))

        assert len(results) == tasks
        assert processed == tasks * ops


class TestConcurrentPipelineExecutionStress:
    async def test_concurrent_executions_stay_stable(self) -> None:
        tasks = _env_int("TEST_STRESS_TASKS", 20)
        max_error_rate = _env_float("TEST_STRESS_MAX_ERROR_RATE", 0.0)

        registry = PipelineRegistry()
        for index in range(4):
            builder = PipelineBuilder(f"stress-{index}")
            builder.add_step(FunctionStep("inc", lambda ctx: 1))
            builder.add_step(FunctionStep("double", lambda ctx: 2))
            registry.register(builder.build())
        manager = PipelineManager(registry)

        names = [f"stress-{index % 4}" for index in range(tasks)]

        async def run_one(name: str):
            return await manager.execute(name)

        results = await asyncio.gather(*(run_one(name) for name in names), return_exceptions=True)
        errors = [result for result in results if isinstance(result, BaseException)]
        error_rate = len(errors) / len(results) if results else 0.0

        assert error_rate <= max_error_rate, (
            f"pipeline stress error rate {error_rate:.3f} exceeded allowed {max_error_rate}"
        )


class TestContinuousLoadStress:
    async def test_continuous_load_for_configured_duration(self) -> None:
        seconds = _env_float("TEST_STRESS_DURATION_SECONDS", 0.2)
        fail_rate = _env_float("TEST_STRESS_FAILURE_RATE", 0.0)
        max_error_rate = _env_float("TEST_STRESS_MAX_ERROR_RATE", 0.0)

        bus = EventBus()
        delivered = 0
        errors = 0

        async def handler(event: StressEvent) -> None:
            nonlocal delivered, errors
            if random.random() < fail_rate:
                errors += 1
                raise RuntimeError("injected stress failure")
            delivered += 1

        await bus.subscribe(StressEvent, handler)

        loop = asyncio.get_running_loop()
        deadline = loop.time() + seconds
        published = 0
        while loop.time() < deadline:
            await bus.publish(StressEvent(sequence=published))
            published += 1

        error_rate = errors / published if published else 0.0

        assert published > 0
        assert error_rate <= max_error_rate, (
            f"continuous load error rate {error_rate:.3f} exceeded allowed {max_error_rate}"
        )
