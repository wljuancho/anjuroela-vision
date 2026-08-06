"""In-process event bus.

Publish/subscribe messaging for domain events. Handlers subscribe to an
event type (class) and receive every subsequently published event of that
type. A failing handler never blocks other subscribers from receiving the
event. Every publish is recorded for observability consumers.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Awaitable, Callable, Dict, List, Optional, Set, Type, Union
from uuid import uuid4

EventHandler = Callable[[Any], Awaitable[None]]
UnsubscribeHandle = Callable[[], None]


@dataclass(frozen=True)
class MessageRecord:
    """Observability record of a message flowing through a bus.

    Attributes:
        message_type: Class name of the message.
        message_id: Identifier of the message (event/command id).
        timestamp: When the message was published/dispatched.
    """

    message_type: str
    message_id: str
    timestamp: datetime


class EventBus:
    """Async pub/sub bus keyed by event type."""

    def __init__(
        self,
        recorder: Optional[Callable[[MessageRecord], None]] = None,
    ) -> None:
        self._subscribers: Dict[Union[type, str], Set[EventHandler]] = {}
        self._records: List[MessageRecord] = []
        self._recorder: Optional[Callable[[MessageRecord], None]] = recorder
        self._lock = asyncio.Lock()

    async def subscribe(self, event_type: Union[type, str], handler: EventHandler) -> UnsubscribeHandle:
        """Subscribe a handler to an event type.

        Args:
            event_type: The event class (or string key) to subscribe to.
            handler: Async callable receiving the event.

        Returns:
            A callable that unsubscribes the handler.
        """
        async with self._lock:
            self._subscribers.setdefault(event_type, set()).add(handler)

        def unsubscribe() -> None:
            subscribers = self._subscribers.get(event_type)
            if subscribers:
                subscribers.discard(handler)

        return unsubscribe

    async def publish(self, event: Any) -> None:
        """Deliver an event to all handlers subscribed to its type.

        Handler failures are isolated: each handler is awaited in its own
        try/except so one failure does not prevent other subscribers from
        receiving the event.

        Args:
            event: The event instance to publish.
        """
        event_type: Union[type, str] = type(event)
        subscribers: List[EventHandler] = []
        async with self._lock:
            subscribers = list(self._subscribers.get(event_type, set()))
            self._record(event)

        for handler in subscribers:
            try:
                await handler(event)
            except Exception:  # noqa: BLE001 - isolation boundary for subscriber handlers
                pass

    def _record(self, event: Any) -> None:
        record = MessageRecord(
            message_type=type(event).__name__,
            message_id=str(getattr(event, "event_id", None) or getattr(event, "id", None) or uuid4()),
            timestamp=getattr(event, "timestamp", None)
            or getattr(event, "occurred_at", None)
            or datetime.utcnow(),
        )
        self._records.append(record)
        if self._recorder is not None:
            self._recorder(record)

    @property
    def records(self) -> List[MessageRecord]:
        """All message records captured by this bus."""
        return list(self._records)
