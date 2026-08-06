"""Pipeline builder and definition.

``PipelineBuilder`` composes an ordered ``PipelineDefinition`` from steps,
rejecting empty or invalid pipelines so they never reach the registry.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

from .context import PipelineStep
from .exceptions import PipelineBuildError


@dataclass(frozen=True)
class PipelineDefinition:
    """An immutable, ordered pipeline ready to register and execute.

    Attributes:
        name: Unique name of the pipeline.
        steps: Ordered tuple of steps to execute.
    """

    name: str
    steps: Tuple[PipelineStep, ...]


class PipelineBuilder:
    """Declarative builder producing a validated ``PipelineDefinition``."""

    def __init__(self, name: str) -> None:
        if not name or not name.strip():
            raise PipelineBuildError("Pipeline name must be a non-empty string")
        self._name: str = name
        self._steps: List[PipelineStep] = []

    def add_step(self, step: PipelineStep) -> "PipelineBuilder":
        """Append a step, preserving order.

        Args:
            step: A step satisfying the ``PipelineStep`` protocol.

        Returns:
            This builder for chaining.

        Raises:
            PipelineBuildError: If the step is not a valid pipeline step.
        """
        self._validate_step(step)
        self._steps.append(step)
        return self

    def build(self) -> PipelineDefinition:
        """Build the pipeline definition.

        Returns:
            The validated pipeline definition.

        Raises:
            PipelineBuildError: If no steps were added.
        """
        if not self._steps:
            raise PipelineBuildError(
                f"Cannot build pipeline '{self._name}': no steps were added"
            )
        return PipelineDefinition(name=self._name, steps=tuple(self._steps))

    def _validate_step(self, step: PipelineStep) -> None:
        name = getattr(step, "name", None)
        if not isinstance(name, str) or not name.strip():
            raise PipelineBuildError(
                "Invalid pipeline step: 'name' must be a non-empty string",
                step_name=str(name or ""),
            )
        run = getattr(step, "run", None)
        if not callable(run):
            raise PipelineBuildError(
                "Invalid pipeline step: 'run(context)' must be a callable",
                step_name=name,
            )
