"""Ingest step.

Validates the ``video_url`` carried by the pipeline seed and materializes
a ``FrameReference`` for the downstream detection step. Failing validation
raises a typed domain error that the manager wraps into a
``PipelineRunError`` for the caller.
"""

from __future__ import annotations

from shared.exceptions import ValidationError

from app.engines.shared.dto import FrameReference
from app.pipelines.context import PipelineContext, PipelineStep


class IngestStep(PipelineStep):
    """Ingestion step producing a validated ``FrameReference``."""

    name = "ingest"

    async def run(self, context: PipelineContext) -> FrameReference:
        """Validate the seed ``video_url`` and expose a frame reference.

        Args:
            context: Shared pipeline state seeded with the request payload.

        Returns:
            The ``FrameReference`` stored in the shared context.

        Raises:
            ValidationError: If ``video_url`` is missing or empty.
        """
        video_url = context.get("video_url")
        if not isinstance(video_url, str) or not video_url.strip():
            raise ValidationError(
                message="video_url is required",
                field_errors={"video_url": "must be a non-empty string"},
            )

        cleaned = video_url.strip()
        context.set("video_url", cleaned)
        frame_reference = FrameReference(source_id=cleaned)
        context.set("frame_reference", frame_reference)
        return frame_reference
