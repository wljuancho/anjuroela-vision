from __future__ import annotations

from datetime import datetime
from typing import Any, Generic, Optional, Protocol, TypeVar, runtime_checkable

T = TypeVar("T")
T_co = TypeVar("T_co", covariant=True)


@runtime_checkable
class DomainEvent(Protocol):
    """Protocol for domain events.

    Domain events represent something meaningful that happened in the domain.
    They are collected by AggregateRoot and dispatched after successful persistence.
    """

    @property
    def event_id(self) -> str:
        """Unique identifier for this event instance."""
        ...

    @property
    def occurred_at(self) -> datetime:
        """Timestamp when the event occurred."""
        ...

    @property
    def event_type(self) -> str:
        """Type identifier for this event class."""
        ...


@runtime_checkable
class Repository(Protocol[T]):
    """Generic repository protocol following DDD patterns.

    Defines the contract for persisting and retrieving aggregate roots.
    Concrete implementations handle the storage mechanism (database, file, etc.).
    """

    def find_by_id(self, entity_id: str) -> Optional[T]:
        """Retrieve an entity by its unique identifier."""
        ...

    def find_all(self) -> list[T]:
        """Retrieve all entities of this type."""
        ...

    def save(self, entity: T) -> T:
        """Persist an entity. Returns the saved entity."""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete an entity by its identifier. Returns True if deleted."""
        ...


@runtime_checkable
class UnitOfWork(Protocol):
    """Unit of Work protocol for transactional boundaries.

    Ensures that multiple repository operations are committed atomically.
    Use as an async context manager:

        async with unit_of_work:
            repo.save(entity)
            # auto-commits on clean exit, rolls back on exception
    """

    async def commit(self) -> None:
        """Commit all changes in this unit of work."""
        ...

    async def rollback(self) -> None:
        """Rollback all changes in this unit of work."""
        ...

    async def __aenter__(self) -> UnitOfWork:
        """Enter the transactional context."""
        ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: Any,
    ) -> None:
        """Exit the transactional context. Commits on success, rolls back on error."""
        ...
