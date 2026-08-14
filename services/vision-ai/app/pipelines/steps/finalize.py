"""Session finalize step.

Aggregates the run results into a ``Session`` marked as completed and
stores it in the shared context. The session is created *inside* the
pipeline so any pipeline run that reaches this step produces a session.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from app.core.domain.entities.session import Session
from app.engines.detection.contracts.dto import DetectionOutput
from app.pipelines.context import PipelineContext, PipelineStep


class SessionFinalizeStep(PipelineStep):
    """Final step materializing the completed ``Session``."""

    name = "finalize"

    def __init__(self, pipeline_name: str) -> None:
        self._pipeline_name = pipeline_name

    async def run(self, context: PipelineContext) -> Session:
        """Build and complete the ``Session`` for the current run.

        Args:
            context: Shared pipeline state with the run results.

        Returns:
            The completed ``Session``, also stored under ``session``.
        """
        video_url: Any = context.get("video_url")
        output: Optional[DetectionOutput] = context.get("detection_output")
        config: Dict[str, Any] = context.get("config") or {}

        session = Session(
            id=context.correlation_id,
            video_metadata={
                "video_url": video_url,
                "correlation_id": context.correlation_id,
                "pipeline_name": self._pipeline_name,
                "total_detections": output.total_detections if output else 0,
                "model_version": output.model_version if output else "",
            },
            config=config,
        )
        session.complete()

        context.set("session", session)
        return session
