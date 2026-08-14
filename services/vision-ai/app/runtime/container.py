"""Dependency injection container.

A lightweight, dependency-free container that registers concrete
implementations against abstractions and resolves them on demand.
Factories receive the container itself so they can resolve their own
dependencies (constructor injection). All bindings are singletons.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, TypeVar

from .exceptions import CircularDependencyError, ContainerResolutionError

T = TypeVar("T")

Factory = Callable[["Container"], Any]


class Container:
    """Registry of abstraction -> factory bindings with lazy singleton resolution."""

    def __init__(self) -> None:
        self._bindings: Dict[type, Factory] = {}
        self._singletons: Dict[type, Any] = {}
        self._resolving: set[type] = set()

    def register(self, abstraction: type, factory: Factory) -> None:
        """Register a factory that builds the concrete implementation for an abstraction.

        Args:
            abstraction: The abstraction (interface/type) consumers depend on.
            factory: Callable receiving the container; used to construct the service.
        """
        if abstraction is None:
            raise ContainerResolutionError("Abstraction must be a non-null type")
        self._bindings[abstraction] = factory
        self._singletons.pop(abstraction, None)

    def resolve(self, abstraction: type[T]) -> T:
        """Resolve the concrete implementation registered for an abstraction.

        The first resolution constructs the instance (singleton), subsequent
        resolutions return the cached instance.

        Args:
            abstraction: The abstraction to resolve.

        Returns:
            The concrete implementation instance.

        Raises:
            ContainerResolutionError: If no binding exists for the abstraction.
            CircularDependencyError: If resolving this abstraction forms a cycle.
        """
        if abstraction is None:
            raise ContainerResolutionError("Abstraction must be a non-null type")

        cached = self._singletons.get(abstraction)
        if cached is not None or abstraction in self._singletons:
            return cached

        factory = self._bindings.get(abstraction)
        if factory is None:
            raise ContainerResolutionError(
                f"No binding registered for abstraction '{_type_name(abstraction)}'",
                abstraction=abstraction,
            )

        if abstraction in self._resolving:
            chain = [_type_name(item) for item in self._resolving] + [_type_name(abstraction)]
            raise CircularDependencyError(abstraction, chain=chain)

        self._resolving.add(abstraction)
        try:
            instance = factory(self)
        finally:
            self._resolving.discard(abstraction)

        self._singletons[abstraction] = instance
        return instance

    def has(self, abstraction: type) -> bool:
        """Return True if a binding or cached singleton exists for the abstraction.

        Performs no resolution, so it never constructs the singleton.

        Args:
            abstraction: The abstraction to check.

        Returns:
            True if the abstraction is registered, False otherwise.
        """
        if abstraction is None:
            return False
        return abstraction in self._bindings or abstraction in self._singletons

    def reset(self) -> None:
        """Clear all cached singletons and bindings."""
        self._bindings.clear()
        self._singletons.clear()
        self._resolving.clear()


def _type_name(value: type) -> str:
    return getattr(value, "__name__", str(value))
