"""In-process MessageBrokerPort adapter with isolated per-instance state."""

from __future__ import annotations

from typing import Any, Awaitable, Callable

Subscriber = Callable[[dict[str, Any]], Awaitable[None]]


class InMemoryMessageBroker:
    """A real in-process implementation of the MessageBrokerPort protocol.

    Subscribers are stored per topic and invoked on publish. Handler failures
    are isolated so one subscriber never blocks the others, mirroring the
    runtime EventBus semantics. State is per instance.
    """

    def __init__(self) -> None:
        self._subscribers: dict[str, list[Subscriber]] = {}
        self._messages: list[tuple[str, dict[str, Any]]] = []
        self._disconnected: bool = False

    @property
    def disconnected(self) -> bool:
        """True once ``disconnect()`` has been called."""
        return self._disconnected

    def published(self, topic: str) -> list[dict[str, Any]]:
        """All messages published to a topic, in publish order."""
        return [message for topic_name, message in self._messages if topic_name == topic]

    def subscriber_count(self, topic: str) -> int:
        """Number of active subscribers on a topic."""
        return len(self._subscribers.get(topic, []))

    async def publish(self, topic: str, message: dict[str, Any]) -> None:
        """Deliver a message to every subscriber of the topic."""
        self._messages.append((topic, message))
        for subscriber in list(self._subscribers.get(topic, [])):
            try:
                await subscriber(message)
            except Exception:  # noqa: BLE001 - isolation boundary for subscribers
                pass

    async def subscribe(self, topic: str, callback: Subscriber) -> None:
        """Register a callback for a topic."""
        self._subscribers.setdefault(topic, []).append(callback)

    async def disconnect(self) -> None:
        """Mark the broker disconnected and drop all subscribers."""
        self._disconnected = True
        self._subscribers.clear()
