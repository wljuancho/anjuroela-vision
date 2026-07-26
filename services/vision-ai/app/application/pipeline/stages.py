from __future__ import annotations

from typing import Protocol, runtime_checkable

from app.application.pipeline.context import PipelineContext
from shared.exceptions import VisionAIError
from shared.result import Result


@runtime_checkable
class PipelineStage(Protocol):
    """Protocol for composable pipeline processing steps.

    Each stage receives a PipelineContext, performs its processing,
    and returns the updated context (or an error).
    """

    @property
    def name(self) -> str:
        """Human-readable name of this pipeline stage."""
        ...

    def process(self, context: PipelineContext) -> Result[PipelineContext, VisionAIError]:
        """Process the pipeline context and return the updated context."""
        ...
