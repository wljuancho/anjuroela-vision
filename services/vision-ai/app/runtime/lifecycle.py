"""Engine lifecycle coordinator.

Coordinates the initialize/start/stop lifecycle across every engine in
the ``EngineRegistry``. Failures are aggregated per engine so one failing
engine does not prevent the others from being processed. Engines are
stopped in reverse start order to bound resource leaks.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, Optional, Tuple

from .engine_registry import EngineRegistry
from .exceptions import EngineLifecycleError


@dataclass(frozen=True)
class LifecycleResult:
    """Aggregate outcome of a lifecycle phase across all engines.

    Attributes:
        phase: The lifecycle phase executed ("initialize", "start", "stop").
        total: Number of engines the phase attempted.
        succeeded: Number of engines that completed the phase successfully.
        failures: Per-engine failures recorded during the phase.
    """

    phase: str
    total: int
    succeeded: int
    failures: Tuple[EngineLifecycleError, ...] = field(default_factory=tuple)

    @property
    def success(self) -> bool:
        """True if no engine failed during the phase."""
        return len(self.failures) == 0


class LifecycleCoordinator:
    """Runs lifecycle phases across all registered engines."""

    def __init__(self, registry: EngineRegistry) -> None:
        self._registry: EngineRegistry = registry
        self._start_order: List[str] = []

    async def initialize(
        self,
        configs: Optional[Mapping[str, Dict[str, Any]]] = None,
    ) -> LifecycleResult:
        """Initialize every registered engine with its configuration."""
        configs = configs or {}
        entries = self._registry.all()
        failures: List[EngineLifecycleError] = []
        succeeded = 0
        for entry in entries:
            config = configs.get(entry.engine_id, {})
            try:
                await entry.engine.initialize(config)
                succeeded += 1
            except Exception as exc:  # noqa: BLE001 - aggregate any failure
                failures.append(EngineLifecycleError("initialize", entry.engine_id, cause=exc))
        return LifecycleResult(
            phase="initialize",
            total=len(entries),
            succeeded=succeeded,
            failures=tuple(failures),
        )

    async def start(self) -> LifecycleResult:
        """Start every registered engine that is not already running."""
        entries = self._registry.all()
        failures: List[EngineLifecycleError] = []
        succeeded = 0
        for entry in entries:
            try:
                await entry.engine.start()
                self._start_order.append(entry.engine_id)
                succeeded += 1
            except Exception as exc:  # noqa: BLE001 - aggregate any failure
                failures.append(EngineLifecycleError("start", entry.engine_id, cause=exc))
        return LifecycleResult(
            phase="start",
            total=len(entries),
            succeeded=succeeded,
            failures=tuple(failures),
        )

    async def stop(self) -> LifecycleResult:
        """Stop every started engine in reverse start order and release resources."""
        by_id = {entry.engine_id: entry for entry in self._registry.all()}
        order = self._start_order or [entry.engine_id for entry in self._registry.all()]
        failures: List[EngineLifecycleError] = []
        succeeded = 0
        for engine_id in reversed(order):
            entry = by_id.get(engine_id)
            if entry is None:
                continue
            try:
                await entry.engine.stop()
                succeeded += 1
            except Exception as exc:  # noqa: BLE001 - aggregate any failure
                failures.append(EngineLifecycleError("stop", engine_id, cause=exc))
        self._start_order.clear()
        return LifecycleResult(
            phase="stop",
            total=len(order),
            succeeded=succeeded,
            failures=tuple(failures),
        )
