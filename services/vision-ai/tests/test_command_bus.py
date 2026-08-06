"""Tests for the in-process command bus."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import pytest

from app.runtime.command_bus import CommandBus
from app.runtime.exceptions import CommandNotFoundError

pytestmark = pytest.mark.unit


@dataclass(frozen=True)
class RunDetection:
    command_id: str
    source: str


@dataclass(frozen=True)
class FailCommand:
    command_id: str


@pytest.mark.asyncio
async def test_register_and_dispatch_returns_result() -> None:
    bus: CommandBus = CommandBus()

    async def handle(cmd: RunDetection) -> dict:
        return {"source": cmd.source, "boxes": []}

    await bus.register(RunDetection, handle)
    result = await bus.dispatch(RunDetection(command_id="c1", source="cam-1"))
    assert result == {"source": "cam-1", "boxes": []}


@pytest.mark.asyncio
async def test_dispatch_without_handler_raises_typed_error() -> None:
    bus: CommandBus = CommandBus()
    with pytest.raises(CommandNotFoundError):
        await bus.dispatch(RunDetection(command_id="c1", source="cam-1"))


@pytest.mark.asyncio
async def test_handler_failure_propagates_to_dispatcher() -> None:
    bus: CommandBus = CommandBus()

    async def handle(_: FailCommand) -> dict:
        raise ValueError("cannot process")

    await bus.register(FailCommand, handle)
    with pytest.raises(ValueError, match="cannot process"):
        await bus.dispatch(FailCommand(command_id="c1"))


@pytest.mark.asyncio
async def test_latest_registration_wins() -> None:
    bus: CommandBus = CommandBus()

    async def first(_: RunDetection) -> str:
        return "first"

    async def second(_: RunDetection) -> str:
        return "second"

    await bus.register(RunDetection, first)
    await bus.register(RunDetection, second)
    result = await bus.dispatch(RunDetection(command_id="c1", source="cam-1"))
    assert result == "second"


@pytest.mark.asyncio
async def test_dispatch_records_message_for_observability() -> None:
    recorded: list = []
    bus: CommandBus = CommandBus(recorder=recorded.append)

    async def handle(cmd: RunDetection) -> str:
        return "ok"

    await bus.register(RunDetection, handle)
    await bus.dispatch(RunDetection(command_id="cmd-123", source="cam-1"))

    assert len(bus.records) == 1
    record = bus.records[0]
    assert record.message_type == "RunDetection"
    assert record.message_id == "cmd-123"
    assert isinstance(record.timestamp, datetime)
    assert recorded[0] is record
