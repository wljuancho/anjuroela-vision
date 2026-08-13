from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


@dataclass
class BaseEntity:
    """Base entity class for all domain objects with identity.

    Entities are distinguished by their identity (id), not their attributes.
    Two entities with the same id are considered equal regardless of other fields.
    """

    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, BaseEntity):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)


@dataclass(frozen=True)
class BaseValueObject:
    """Base value object class with equality by value.

    Value objects are immutable and distinguished by their attributes.
    Two value objects with the same attributes are considered equal.
    """

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, self.__class__):
            return NotImplemented
        return self.__dict__ == other.__dict__

    def __hash__(self) -> int:
        return hash(tuple(sorted(self.__dict__.items())))


@dataclass
class AggregateRoot(BaseEntity):
    """Aggregate root base class with domain event collection.

    Aggregate roots are the consistency boundaries of the domain.
    They collect domain events that are dispatched after successful persistence.
    """

    _events: list[Any] = field(default_factory=list, init=False, repr=False)

    def raise_event(self, event: Any) -> None:
        """Add a domain event to the pending events list."""
        self._events.append(event)
        self.updated_at = datetime.now(timezone.utc)

    def collect_events(self) -> list[Any]:
        """Collect and clear all pending domain events.

        Returns all accumulated events and resets the internal list.
        Typically called by the repository after successful persistence.
        """
        events = list(self._events)
        self._events.clear()
        return events
