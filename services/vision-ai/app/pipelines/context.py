"""Pipeline context and step contract.

``PipelineContext`` carries the shared state, correlation identifier, and
cancellation signal for a single pipeline run. ``PipelineStep`` is the
protocol every pipeline step satisfies, keeping the manager decoupled
from specific engines.
"""

from __future__ import annotations

import asyncio
from typing import Any, Dict, Optional, Protocol, runtime_checkable
from uuid import uuid4


@runtime_checkable
class PipelineStep(Protocol):
    """Contract for a single pipeline step.

    Steps expose a stable ``name`` and an async ``run`` that operates on
    the shared ``PipelineContext``. Implementations may be engine adapters
    or pure transform steps; the pipeline runtime never knows the concrete
    type.
    """

    name: str

    async def run(self, context: PipelineContext) -> Any:
        """Execute the step against the shared pipeline context."""
        ...


class PipelineContext:
    """Shared state and cancellation for a single pipeline run.

    Attributes:
        correlation_id: Unique identifier for this run, propagated to steps.
        is_cancelled: True once the run has been cancelled via ``cancel()``.
    """

    def __init__(
        self,
        correlation_id: Optional[str] = None,
        initial_state: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.correlation_id: str = correlation_id or str(uuid4())
        self._state: Dict[str, Any] = dict(initial_state) if initial_state else {}
        self._cancelled = asyncio.Event()

    def get(self, key: str, default: Any = None) -> Any:
        """Read a value from the shared state, or ``default`` if absent."""
        return self._state.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Store a value in the shared state."""
        self._state[key] = value

    def has(self, key: str) -> bool:
        """Return whether the shared state contains a key."""
        return key in self._state

    def cancel(self) -> None:
        """Signal cancellation for the current run."""
        self._cancelled.set()

    @property
    def is_cancelled(self) -> bool:
        """True once cancellation has been requested."""
        return self._cancelled.is_set()

    async def wait_for_cancellation(self) -> None:
        """Wait until this run is cancelled (for cooperative cancellation)."""
        await self._cancelled.wait()
