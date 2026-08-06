"""Tests for the in-process event bus."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import pytest

from app.runtime.event_bus import EventBus

pytestmark = pytest.mark.unit


@dataclass(frozen=True)
class EngineStarted:
    event_id: str
    engine_id: str


@dataclass(frozen=True)
class EngineStopped:
    event_id: str
    engine_id: str


@pytest.mark.asyncio
async def test_publish_delivers_to_all_subscribers() -> None:
    bus = EventBus()
    received: list[EngineStarted] = []

    async def record_a(event: EngineStarted) -> None:
        received.append(event)

    async def record_b(event: EngineStarted) -> None:
        received.append(event)

    await bus.subscribe(EngineStarted, record_a)
    await bus.subscribe(EngineStarted, record_b)
    event = EngineStarted(event_id="e1", engine_id="det-1")
    await bus.publish(event)
    assert received == [event, event]


@pytest.mark.asyncio
async def test_handler_isolation_does_not_block_others() -> None:
    bus = EventBus()
    received: list[str] = []

    async def failing_handler(_: EngineStarted) -> None:
        raise RuntimeError("boom")

    async def record(event: EngineStarted) -> None:
        received.append(event.engine_id)

    await bus.subscribe(EngineStarted, failing_handler)
    await bus.subscribe(EngineStarted, record)

    await bus.publish(EngineStarted(event_id="e1", engine_id="det-1"))
    assert received == ["det-1"]


@pytest.mark.asyncio
async def test_unsubscribe_stops_delivery() -> None:
    bus = EventBus()
    received: list[EngineStarted] = []

    async def record(event: EngineStarted) -> None:
        received.append(event)

    unsubscribe = await bus.subscribe(EngineStarted, record)
    unsubscribe()
    await bus.publish(EngineStarted(event_id="e1", engine_id="det-1"))
    assert received == []


@pytest.mark.asyncio
async def test_publish_with_no_subscribers_succeeds() -> None:
    bus = EventBus()
    await bus.publish(EngineStarted(event_id="e1", engine_id="det-1"))


@pytest.mark.asyncio
async def test_event_isolated_by_type() -> None:
    bus = EventBus()
    received: list[EngineStopped] = []

    async def record(event: EngineStopped) -> None:
        received.append(event)

    await bus.subscribe(EngineStarted, lambda _: None)
    await bus.subscribe(EngineStopped, record)
    await bus.publish(EngineStarted(event_id="e1", engine_id="det-1"))
    assert received == []


@pytest.mark.asyncio
async def test_publish_records_message_for_observability() -> None:
    recorded: list = []
    bus = EventBus(recorder=recorded.append)
    event = EngineStarted(event_id="evt-123", engine_id="det-1")
    await bus.publish(event)

    assert len(bus.records) == 1
    record = bus.records[0]
    assert record.message_type == "EngineStarted"
    assert record.message_id == "evt-123"
    assert isinstance(record.timestamp, datetime)
    assert recorded[0] is record
