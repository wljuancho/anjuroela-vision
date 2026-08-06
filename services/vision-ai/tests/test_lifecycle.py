"""Tests for the engine lifecycle coordinator."""

from __future__ import annotations

from typing import Any, List, Optional, Set, Tuple

import pytest

from app.runtime.engine_registry import EngineRegistry
from app.runtime.exceptions import EngineLifecycleError
from app.runtime.lifecycle import LifecycleCoordinator

pytestmark = pytest.mark.unit


class FakeEngine:
    def __init__(self, engine_id: str, engine_type: str, record: List[Tuple[str, str]]) -> None:
        self.engine_id = engine_id
        self.engine_type = engine_type
        self._record = record
        self._fail_phases: Set[str] = set()
        self._started = False

    def fail_in(self, *phases: str) -> None:
        self._fail_phases.update(phases)

    async def initialize(self, config: Optional[dict[str, Any]] = None) -> None:
        self._record.append(("initialize", self.engine_id))
        if "initialize" in self._fail_phases:
            raise RuntimeError(f"{self.engine_id} init failed")

    async def start(self) -> None:
        self._record.append(("start", self.engine_id))
        if "start" in self._fail_phases:
            raise RuntimeError(f"{self.engine_id} start failed")
        self._started = True

    async def stop(self) -> None:
        self._record.append(("stop", self.engine_id))
        if "stop" in self._fail_phases:
            raise RuntimeError(f"{self.engine_id} stop failed")
        self._started = False


def make_coordinator(*engines: FakeEngine) -> LifecycleCoordinator:
    registry = EngineRegistry()
    for engine in engines:
        registry.register(engine.engine_type, engine.engine_id, engine)
    return LifecycleCoordinator(registry)


@pytest.mark.asyncio
async def test_initialize_runs_all_engines_with_config() -> None:
    record: List[Tuple[str, str]] = []
    a = FakeEngine("a", "detection", record)
    b = FakeEngine("b", "tracking", record)
    coordinator = make_coordinator(a, b)

    result = await coordinator.initialize(configs={"a": {"threshold": 0.5}})

    assert result.phase == "initialize"
    assert result.total == 2
    assert result.succeeded == 2
    assert result.success
    assert record == [("initialize", "a"), ("initialize", "b")]


@pytest.mark.asyncio
async def test_start_then_stop_reverse_order() -> None:
    record: List[Tuple[str, str]] = []
    a = FakeEngine("a", "detection", record)
    b = FakeEngine("b", "tracking", record)
    coordinator = make_coordinator(a, b)

    await coordinator.initialize()
    await coordinator.start()
    await coordinator.stop()

    assert record == [
        ("initialize", "a"),
        ("initialize", "b"),
        ("start", "a"),
        ("start", "b"),
        ("stop", "b"),
        ("stop", "a"),
    ]


@pytest.mark.asyncio
async def test_start_failure_aggregates_but_continues() -> None:
    record: List[Tuple[str, str]] = []
    good = FakeEngine("good", "detection", record)
    bad = FakeEngine("bad", "tracking", record)
    bad.fail_in("start")
    coordinator = make_coordinator(good, bad)

    result = await coordinator.start()

    assert not result.success
    assert result.succeeded == 1
    assert len(result.failures) == 1
    failure = result.failures[0]
    assert isinstance(failure, EngineLifecycleError)
    assert failure.phase == "start"
    assert failure.engine_id == "bad"
    assert record == [("start", "good"), ("start", "bad")]


@pytest.mark.asyncio
async def test_initialize_failure_does_not_block_others() -> None:
    record: List[Tuple[str, str]] = []
    bad = FakeEngine("bad", "detection", record)
    bad.fail_in("initialize")
    good = FakeEngine("good", "tracking", record)
    coordinator = make_coordinator(bad, good)

    result = await coordinator.initialize()

    assert not result.success
    assert result.succeeded == 1
    assert [failure.engine_id for failure in result.failures] == ["bad"]
    assert record == [("initialize", "bad"), ("initialize", "good")]


@pytest.mark.asyncio
async def test_stop_failure_aggregates() -> None:
    record: List[Tuple[str, str]] = []
    bad = FakeEngine("bad", "detection", record)
    bad.fail_in("stop")
    good = FakeEngine("good", "tracking", record)
    coordinator = make_coordinator(bad, good)

    await coordinator.start()
    result = await coordinator.stop()

    assert not result.success
    assert result.succeeded == 1
    assert [failure.engine_id for failure in result.failures] == ["bad"]


@pytest.mark.asyncio
async def test_stop_with_no_started_engines_succeeds() -> None:
    record: List[Tuple[str, str]] = []
    engine = FakeEngine("a", "detection", record)
    coordinator = make_coordinator(engine)

    result = await coordinator.stop()

    assert result.success
    assert result.succeeded == 1
