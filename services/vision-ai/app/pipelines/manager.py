"""Pipeline manager.

Executes registered pipelines step by step against a fresh
``PipelineContext`` per run. A step failure aborts the run with a typed
``PipelineRunError`` carrying the failing step, and ``stop()`` cancels the
active run through the context.
"""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

from .builder import PipelineDefinition
from .context import PipelineContext
from .exceptions import PipelineRunError
from .registry import PipelineRegistry


class PipelineStatus(Enum):
    """Lifecycle state of a registered pipeline."""

    IDLE = "idle"
    RUNNING = "running"


@dataclass(frozen=True)
class PipelineRunResult:
    """Outcome of a successful pipeline run.

    Attributes:
        pipeline_name: Name of the executed pipeline.
        correlation_id: Correlation identifier of the run.
        step_results: Ordered (step_name, result) pairs.
        duration_ms: Total execution time in milliseconds.
    """

    pipeline_name: str
    correlation_id: str
    step_results: Tuple[Tuple[str, Any], ...]
    duration_ms: float
    metadata: Dict[str, Any] = field(default_factory=dict)


class PipelineManager:
    """Runs registered pipelines and manages their lifecycle."""

    def __init__(self, registry: PipelineRegistry) -> None:
        self._registry: PipelineRegistry = registry
        self._running: Dict[str, PipelineContext] = {}
        self._lock = asyncio.Lock()

    async def execute(
        self,
        name: str,
        seed: Optional[Dict[str, Any]] = None,
    ) -> PipelineRunResult:
        """Execute a registered pipeline on a fresh context.

        Args:
            name: Registered pipeline name.
            seed: Optional initial state written into the fresh context
                before any step runs (e.g. an inbound request payload).

        Returns:
            The run result on success.

        Raises:
            PipelineNotFoundError: If the pipeline is not registered.
            PipelineRunError: If a step fails or the run is cancelled.
        """
        definition = self._registry.resolve(name)
        context = PipelineContext(initial_state=seed)

        async with self._lock:
            self._running[name] = context

        started = time.monotonic()
        results: List[Tuple[str, Any]] = []
        try:
            for step in definition.steps:
                if context.is_cancelled:
                    raise PipelineRunError(
                        name,
                        step_name=getattr(step, "name", None),
                        reason="cancelled",
                    )
                try:
                    result = await step.run(context)
                except PipelineRunError:
                    raise
                except Exception as exc:  # noqa: BLE001 - wrap any step failure
                    raise PipelineRunError(
                        name,
                        step_name=getattr(step, "name", None),
                        reason="step failed",
                        cause=exc,
                    ) from exc
                results.append((step.name, result))
        finally:
            async with self._lock:
                self._running.pop(name, None)

        duration_ms = (time.monotonic() - started) * 1000.0
        return PipelineRunResult(
            pipeline_name=name,
            correlation_id=context.correlation_id,
            step_results=tuple(results),
            duration_ms=duration_ms,
        )

    async def stop(self, name: str) -> None:
        """Request cancellation of the active run of a pipeline.

        Args:
            name: Registered pipeline name.

        Raises:
            PipelineNotFoundError: If the pipeline is not registered.
        """
        self._registry.resolve(name)
        async with self._lock:
            context = self._running.get(name)
        if context is not None:
            context.cancel()

    def status(self, name: str) -> PipelineStatus:
        """Report whether a registered pipeline is idle or running.

        Args:
            name: Registered pipeline name.

        Raises:
            PipelineNotFoundError: If the pipeline is not registered.
        """
        self._registry.resolve(name)
        return PipelineStatus.RUNNING if name in self._running else PipelineStatus.IDLE

    @property
    def running_pipelines(self) -> Tuple[str, ...]:
        """Names of pipelines currently executing."""
        return tuple(self._running)
