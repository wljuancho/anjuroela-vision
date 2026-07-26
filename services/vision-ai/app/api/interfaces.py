from __future__ import annotations

from typing import Any, Callable, Optional, Protocol, Type, TypeVar, runtime_checkable

T = TypeVar("T")


@runtime_checkable
class MiddlewareFactory(Protocol):
    """Protocol for creating FastAPI middleware callables.

    Middleware factories produce ASGI-compatible middleware functions.
    Register them during application setup to add cross-cutting concerns
    (logging, authentication, rate limiting, etc.).
    """

    def create(self) -> Callable[..., Any]:
        """Create and return a middleware callable.

        The returned callable must conform to the ASGI middleware signature.
        """
        ...


@runtime_checkable
class DependencyProvider(Protocol):
    """Protocol for registering and resolving dependencies.

    Provides a simple DI container pattern for FastAPI's dependency injection.
    Register implementations during startup, resolve them in route handlers.
    """

    def register(self, interface: Type[T], implementation: T) -> None:
        """Register an implementation for an interface."""
        ...

    def resolve(self, interface: Type[T]) -> T:
        """Resolve an implementation for the given interface.

        Raises KeyError if no implementation is registered.
        """
        ...

    def has(self, interface: Type[T]) -> bool:
        """Check if an implementation is registered for the interface."""
        ...
