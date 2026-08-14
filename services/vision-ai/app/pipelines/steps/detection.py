"""Detection step.

Consumes the ``FrameReference`` produced by the ingest step and runs the
configured detection engine over it, publishing the ``DetectionOutput``
into the shared context for the finalize step.
"""

from __future__ import annotations

from typing import Any, Dict

from app.engines.detection import IDetectionEngine
from app.engines.detection.contracts.dto import DetectionInput, DetectionOutput
from app.engines.detection.contracts.exceptions import DetectionInputException
from app.engines.shared.dto import FrameReference
from app.pipelines.context import PipelineContext, PipelineStep


class DetectionStep(PipelineStep):
    """Detection step delegating to an ``IDetectionEngine``."""

    name = "detect"

    def __init__(self, engine: IDetectionEngine) -> None:
        self._engine = engine

    async def run(self, context: PipelineContext) -> DetectionOutput:
        """Detect objects in the frame produced by the previous step.

        Args:
            context: Shared pipeline state containing the ``frame_reference``.

        Returns:
            The ``DetectionOutput`` stored in the shared context.

        Raises:
            DetectionInputException: If no frame reference is available.
        """
        frame_reference: Any = context.get("frame_reference")
        if not isinstance(frame_reference, FrameReference):
            raise DetectionInputException(
                message="No frame reference available for detection"
            )

        config: Dict[str, Any] = context.get("config") or {}
        threshold = float(config.get("confidence_threshold", 0.5))
        input_data = DetectionInput(frame=frame_reference, confidence_threshold=threshold)

        output = await self._engine.detect(input_data)
        context.set("detection_output", output)
        context.set("detections", output.detected_objects)
        return output
