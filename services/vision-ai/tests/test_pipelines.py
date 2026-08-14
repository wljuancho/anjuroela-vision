"""Tests for the pipeline runtime (builder, registry, context, manager)."""

from __future__ import annotations

import asyncio
from typing import Any, Callable, List

import pytest

from app.pipelines.builder import PipelineBuilder
from app.pipelines.context import PipelineContext
from app.pipelines.exceptions import (
    PipelineBuildError,
    PipelineNotFoundError,
    PipelineRegistrationError,
    PipelineRunError,
)
from app.pipelines.manager import PipelineManager, PipelineStatus
from app.pipelines.registry import PipelineRegistry

pytestmark = pytest.mark.integration


class FunctionStep:
    """Minimal step satisfying the PipelineStep protocol."""

    def __init__(self, name: str, fn: Callable[[PipelineContext], Any]) -> None:
        self.name = name
        self.fn = fn

    async def run(self, context: PipelineContext) -> Any:
        return await self.fn(context)


def build(name: str = "pipeline", *steps: PipelineContext | Any) -> Any:
    builder = PipelineBuilder(name)
    for step in steps:
        builder.add_step(step)
    return builder.build()


# --- PipelineContext ---

def test_context_creates_unique_correlation_id() -> None:
    first = PipelineContext()
    second = PipelineContext()
    assert first.correlation_id
    assert first.correlation_id != second.correlation_id


def test_context_shares_state_between_steps() -> None:
    ctx = PipelineContext()
    ctx.set("count", 3)
    assert ctx.get("count") == 3
    assert ctx.has("count")
    assert ctx.get("missing") is None
    assert ctx.get("missing", "fallback") == "fallback"


def test_context_cancellation_signal() -> None:
    ctx = PipelineContext()
    assert not ctx.is_cancelled
    ctx.cancel()
    assert ctx.is_cancelled


def test_context_accepts_initial_state() -> None:
    ctx = PipelineContext(
        initial_state={
            "video_url": "https://example.test/v.mp4",
            "config": {"confidence_threshold": 0.7},
        }
    )
    assert ctx.get("video_url") == "https://example.test/v.mp4"
    assert ctx.get("config") == {"confidence_threshold": 0.7}
    assert ctx.has("video_url")
    assert ctx.get("missing") is None


def test_context_initial_state_is_copied_not_shared() -> None:
    seed = {"video_url": "https://example.test/v.mp4"}
    ctx = PipelineContext(initial_state=seed)
    seed["video_url"] = "mutated"
    assert ctx.get("video_url") == "https://example.test/v.mp4"


# --- PipelineBuilder ---

def test_builder_preserves_step_order() -> None:
    step_a = FunctionStep("a", lambda ctx: "a")
    step_b = FunctionStep("b", lambda ctx: "b")
    definition = build("p", step_a, step_b)
    assert [step.name for step in definition.steps] == ["a", "b"]


def test_builder_rejects_empty_pipeline() -> None:
    with pytest.raises(PipelineBuildError):
        build("p")


def test_builder_rejects_invalid_step() -> None:
    builder = PipelineBuilder("p")
    with pytest.raises(PipelineBuildError):
        builder.add_step("not-a-step")  # type: ignore[arg-type]


def test_builder_rejects_step_without_name() -> None:
    async def run(_: PipelineContext) -> None:
        return None

    invalid = type("Invalid", (), {"run": run})()
    builder = PipelineBuilder("p")
    with pytest.raises(PipelineBuildError):
        builder.add_step(invalid)  # type: ignore[arg-type]


# --- PipelineRegistry ---

def test_registry_register_and_resolve() -> None:
    definition = build("p", FunctionStep("a", lambda ctx: "a"))
    registry = PipelineRegistry()
    registry.register(definition)
    assert registry.resolve("p") is definition


def test_registry_rejects_duplicate_name() -> None:
    definition = build("p", FunctionStep("a", lambda ctx: "a"))
    registry = PipelineRegistry()
    registry.register(definition)
    with pytest.raises(PipelineRegistrationError):
        registry.register(definition)


def test_registry_raises_not_found_for_unknown() -> None:
    registry = PipelineRegistry()
    with pytest.raises(PipelineNotFoundError):
        registry.resolve("missing")


# --- PipelineManager ---

async def register(registry: PipelineRegistry, name: str, *steps: Any) -> None:
    definition = build(name, *steps)
    registry.register(definition)


@pytest.mark.asyncio
async def test_manager_runs_steps_in_order_on_fresh_context() -> None:
    registry = PipelineRegistry()
    order: list[str] = []

    async def step_a(ctx: PipelineContext) -> None:
        order.append("a")

    async def step_b(ctx: PipelineContext) -> None:
        order.append("b")

    await register(
        registry,
        "p",
        FunctionStep("a", step_a),
        FunctionStep("b", step_b),
    )
    manager = PipelineManager(registry)
    result = await manager.execute("p")
    assert order == ["a", "b"]
    assert result.pipeline_name == "p"
    assert result.correlation_id
    assert [name for name, _ in result.step_results] == ["a", "b"]


@pytest.mark.asyncio
async def test_manager_shares_state_through_context() -> None:
    registry = PipelineRegistry()
    seen: list[Any] = []

    async def producer(ctx: PipelineContext) -> int:
        ctx.set("value", 42)
        return 42

    async def consumer(ctx: PipelineContext) -> None:
        seen.append(ctx.get("value"))

    await register(registry, "p", FunctionStep("producer", producer), FunctionStep("consumer", consumer))
    manager = PipelineManager(registry)
    await manager.execute("p")
    assert seen == [42]


@pytest.mark.asyncio
async def test_manager_aborts_on_step_failure() -> None:
    registry = PipelineRegistry()
    reached: list[str] = []

    async def fail(_: PipelineContext) -> None:
        raise RuntimeError("step boom")

    async def never(_: PipelineContext) -> None:
        reached.append("never")

    await register(registry, "p", FunctionStep("fail", fail), FunctionStep("never", never))
    manager = PipelineManager(registry)

    with pytest.raises(PipelineRunError) as excinfo:
        await manager.execute("p")
    assert excinfo.value.step_name == "fail"
    assert "step boom" in str(excinfo.value.__cause__)
    assert reached == []


@pytest.mark.asyncio
async def test_manager_reports_status() -> None:
    registry = PipelineRegistry()
    manager = PipelineManager(registry)
    await register(registry, "p", FunctionStep("a", lambda ctx: "a"))
    assert manager.status("p") is PipelineStatus.IDLE

    started = asyncio.Event()

    async def blocking(ctx: PipelineContext) -> None:
        started.set()
        await ctx.wait_for_cancellation()

    async def after(ctx: PipelineContext) -> None:
        pass

    await register(
        registry,
        "q",
        FunctionStep("block", blocking),
        FunctionStep("after", after),
    )
    task = asyncio.create_task(manager.execute("q"))
    await started.wait()
    assert manager.status("q") is PipelineStatus.RUNNING
    await manager.stop("q")
    with pytest.raises(PipelineRunError):
        await task
    assert manager.status("q") is PipelineStatus.IDLE


@pytest.mark.asyncio
async def test_manager_stop_cancels_active_run() -> None:
    registry = PipelineRegistry()
    started = asyncio.Event()
    reached: list[str] = []

    async def blocking(ctx: PipelineContext) -> None:
        started.set()
        await ctx.wait_for_cancellation()

    async def after(ctx: PipelineContext) -> None:
        reached.append("after")

    await register(
        registry,
        "p",
        FunctionStep("block", blocking),
        FunctionStep("after", after),
    )
    manager = PipelineManager(registry)
    task = asyncio.create_task(manager.execute("p"))
    await started.wait()

    await manager.stop("p")
    with pytest.raises(PipelineRunError) as excinfo:
        await task
    assert excinfo.value.reason == "cancelled"
    assert reached == []


@pytest.mark.asyncio
async def test_manager_execute_seeds_context_state() -> None:
    registry = PipelineRegistry()
    seen: list[Any] = []

    async def read(ctx: PipelineContext) -> None:
        seen.append(ctx.get("video_url"))

    await register(registry, "p", FunctionStep("read", read))
    manager = PipelineManager(registry)
    await manager.execute("p", seed={"video_url": "https://example.test/v.mp4"})
    assert seen == ["https://example.test/v.mp4"]


@pytest.mark.asyncio
async def test_manager_execute_without_seed_leaves_state_empty() -> None:
    registry = PipelineRegistry()
    seen: list[Any] = []

    async def read(ctx: PipelineContext) -> None:
        seen.append(ctx.has("anything"))

    await register(registry, "p", FunctionStep("read", read))
    manager = PipelineManager(registry)
    await manager.execute("p")
    assert seen == [False]
