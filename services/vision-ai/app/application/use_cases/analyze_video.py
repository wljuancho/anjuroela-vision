"""Analyze video use case implementation.

Synchronous implementation of the ``AnalyzeVideoUseCase`` protocol. The
underlying pipeline manager is asynchronous, so each execution bridges to
a fresh event loop via ``asyncio.run``. The manager's primitives are safe
to reuse across those loops (verified for the supported Python version),
and this keeps the API contract synchronous while the pipeline runtime
stays async.
"""

from __future__ import annotations

import asyncio

from shared.exceptions import VisionAIError
from shared.result import Error, Ok, Result

from app.application.dto import AnalyzeVideoRequest
from app.core.domain.entities.session import Session
from app.pipelines.exceptions import PipelineError
from app.pipelines.manager import PipelineManager


class AnalyzeVideoUseCaseImpl:
    """Runs the ``analyze`` pipeline and returns the resulting session."""

    def __init__(self, pipeline_manager: PipelineManager, pipeline_name: str = "analyze") -> None:
        self._pipeline_manager = pipeline_manager
        self._pipeline_name = pipeline_name

    def execute(self, request: AnalyzeVideoRequest) -> Result[Session, VisionAIError]:
        """Execute the video analysis pipeline synchronously.

        Args:
            request: The analysis request DTO.

        Returns:
            ``Ok`` with the completed session on success, ``Error`` with a
            typed ``VisionAIError`` on failure.
        """
        try:
            run = asyncio.run(
                self._pipeline_manager.execute(
                    self._pipeline_name,
                    seed=request.model_dump(),
                )
            )
        except PipelineError as exc:
            return Error(self._to_error(exc))

        sessions = [value for name, value in run.step_results if name == "finalize"]
        if not sessions or not isinstance(sessions[0], Session):
            return Error(
                VisionAIError(
                    message=f"Pipeline '{self._pipeline_name}' finished without a session",
                    error_code="PIPELINE_NO_SESSION",
                    details={"pipeline_name": self._pipeline_name},
                )
            )

        session = sessions[0]
        metadata = dict(session.video_metadata or {})
        metadata["duration_ms"] = round(run.duration_ms, 3)
        session.video_metadata = metadata
        return Ok(session)

    @staticmethod
    def _to_error(exc: PipelineError) -> VisionAIError:
        cause = exc.__cause__
        if isinstance(cause, VisionAIError):
            return cause
        return VisionAIError(
            message=str(exc) or exc.message,
            error_code=exc.error_code,
            details=exc.details,
            cause=cause,
        )
