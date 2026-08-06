"""In-process command bus.

Dispatch commands to registered handlers. Each command type has a single
handler; dispatching with no handler raises a typed error, and handler
failures propagate to the dispatcher. Every dispatch is recorded for
observability consumers.
"""

from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Any, Awaitable, Callable, Dict, Generic, List, Optional, TypeVar, Union
from uuid import uuid4

from .event_bus import MessageRecord
from .exceptions import CommandNotFoundError

T = TypeVar("T")
R = TypeVar("R")

CommandHandler = Callable[[T], Awaitable[R]]


class CommandBus(Generic[T, R]):
    """Async command bus routing commands to registered handlers."""

    def __init__(
        self,
        recorder: Optional[Callable[[MessageRecord], None]] = None,
    ) -> None:
        self._handlers: Dict[Union[type, str], CommandHandler[Any, Any]] = {}
        self._records: List[MessageRecord] = []
        self._recorder: Optional[Callable[[MessageRecord], None]] = recorder
        self._lock = asyncio.Lock()

    async def register(self, command_type: Union[type, str], handler: CommandHandler[T, R]) -> None:
        """Register the handler for a command type.

        Args:
            command_type: The command class (or string key) to handle.
            handler: Async callable receiving the command and returning the result.
        """
        async with self._lock:
            self._handlers[command_type] = handler

    async def dispatch(self, command: T) -> R:
        """Dispatch a command to its registered handler.

        Args:
            command: The command instance to dispatch.

        Returns:
            The handler result.

        Raises:
            CommandNotFoundError: If no handler is registered for the command type.
        """
        command_type: Union[type, str] = type(command)
        async with self._lock:
            handler = self._handlers.get(command_type)
            self._record(command)
        if handler is None:
            raise CommandNotFoundError(command_type=type(command))
        return await handler(command)

    def _record(self, command: Any) -> None:
        record = MessageRecord(
            message_type=type(command).__name__,
            message_id=str(getattr(command, "command_id", None) or getattr(command, "id", None) or uuid4()),
            timestamp=getattr(command, "timestamp", None) or datetime.utcnow(),
        )
        self._records.append(record)
        if self._recorder is not None:
            self._recorder(record)

    @property
    def records(self) -> List[MessageRecord]:
        """All message records captured by this bus."""
        return list(self._records)
