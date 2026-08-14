"""Concrete ``DependencyProvider`` backed by the runtime DI container.

Implements the ``DependencyProvider`` protocol from ``app.api.interfaces``
so FastAPI can register and resolve dependencies through the runtime
``Container``. Implementations are registered as singletons: the first
``resolve`` constructs the instance (via the container factory), later
resolves return the cached instance.
"""

from __future__ import annotations

from typing import Type, TypeVar

from app.api.interfaces import DependencyProvider
from app.runtime.container import Container

T = TypeVar("T")


class ContainerDependencyProvider(DependencyProvider):
    """Adapter exposing the runtime container through the provider protocol."""

    def __init__(self, container: Container) -> None:
        self._container = container

    def register(self, interface: Type[T], implementation: T) -> None:
        """Register an implementation instance for an interface."""
        self._container.register(interface, lambda c: implementation)

    def resolve(self, interface: Type[T]) -> T:
        """Resolve the implementation for the given interface."""
        return self._container.resolve(interface)

    def has(self, interface: Type[T]) -> bool:
        """Return True if an implementation is registered for the interface."""
        return self._container.has(interface)
