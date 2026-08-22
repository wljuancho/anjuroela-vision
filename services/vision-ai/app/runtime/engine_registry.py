"""Engine registry.

Central registry for AI engine instances. Engines are registered by
engine type and unique identifier, and resolved by type (primary
instance) or by identifier. Engine types are validated against the set
of known engine contracts defined by the shared ``IEngine`` base.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Tuple

from .exceptions import EngineNotFoundError, EngineRegistrationError

KNOWN_ENGINE_TYPES = frozenset({
    "detection",
    "recognition",
    "tracking",
    "spatial_memory",
    "classification",
    "counting",
    "inference",
    "comparison",
    "assistant",
    "learning",
    "training",
    "quality",
})


@dataclass(frozen=True)
class EngineEntry:
    """A registered engine instance with its type and identifier."""

    engine_type: str
    engine_id: str
    engine: Any


class EngineRegistry:
    """Registry storing engine instances keyed by type and identifier.

    Resolution by type returns the primary (first-registered) instance of
    that type; resolution by identifier returns the matching instance.
    """

    def __init__(self, known_engine_types: Iterable[str] = KNOWN_ENGINE_TYPES) -> None:
        self._known_types: frozenset[str] = frozenset(known_engine_types)
        self._by_id: Dict[str, EngineEntry] = {}
        self._by_type: Dict[str, List[str]] = {}

    def register(self, engine_type: str, engine_id: str, engine: Any) -> None:
        """Register an engine instance under a type and unique identifier.

        Args:
            engine_type: Engine type, validated against known engine contracts.
            engine_id: Unique identifier for this engine instance.
            engine: The engine instance.

        Raises:
            EngineRegistrationError: If the type is unknown or the id already exists.
        """
        if engine_type not in self._known_types:
            raise EngineRegistrationError(
                f"Unknown engine type '{engine_type}'. Known types: {sorted(self._known_types)}",
                engine_type=engine_type,
            )

        if engine_id in self._by_id:
            raise EngineRegistrationError(
                f"An engine with id '{engine_id}' is already registered",
                engine_type=engine_type,
                engine_id=engine_id,
            )

        entry = EngineEntry(engine_type=engine_type, engine_id=engine_id, engine=engine)
        self._by_id[engine_id] = entry
        self._by_type.setdefault(engine_type, []).append(engine_id)

    def resolve(self, engine_type: str) -> Any:
        """Resolve the primary engine instance of the given type.

        Args:
            engine_type: Engine type to resolve.

        Returns:
            The first-registered engine instance of that type.

        Raises:
            EngineNotFoundError: If no engine of the type is registered.
        """
        ids = self._by_type.get(engine_type)
        if not ids:
            raise EngineNotFoundError(
                f"No engine registered for type '{engine_type}'",
                engine_type=engine_type,
            )
        return self._by_id[ids[0]].engine

    def resolve_by_id(self, engine_id: str) -> Any:
        """Resolve an engine instance by its unique identifier.

        Args:
            engine_id: Unique identifier of the engine.

        Returns:
            The matching engine instance.

        Raises:
            EngineNotFoundError: If no engine with the id is registered.
        """
        entry = self._by_id.get(engine_id)
        if entry is None:
            raise EngineNotFoundError(
                f"No engine registered with id '{engine_id}'",
                engine_id=engine_id,
            )
        return entry.engine

    def all(self) -> List[EngineEntry]:
        """Return all registered engine entries."""
        return list(self._by_id.values())

    def entries_for(self, engine_type: str) -> List[EngineEntry]:
        """Return all registered entries of a given type (empty if none)."""
        return [self._by_id[engine_id] for engine_id in self._by_type.get(engine_type, [])]

    def known_engine_types(self) -> Tuple[str, ...]:
        """Return the accepted engine types."""
        return tuple(sorted(self._known_types))
