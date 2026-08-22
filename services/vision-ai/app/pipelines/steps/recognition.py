"""Optional recognition step for detected physical regions."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.engines.detection.contracts.dto import DetectionOutput
from app.engines.recognition import IRecognitionEngine
from app.engines.recognition.contracts.dto import RecognitionInput, RecognitionOutput
from app.engines.shared.dto import DetectedObject
from app.engines.shared.vision_dto import PhysicalObjectType
from app.pipelines.context import PipelineContext, PipelineStep


class RecognitionStep(PipelineStep):
    """Delegate detected regions to an optional catalog recognizer."""

    name = "recognize"

    def __init__(self, engine: Optional[IRecognitionEngine] = None) -> None:
        self._engine = engine

    async def run(self, context: PipelineContext) -> List[RecognitionOutput]:
        """Recognize each detected object, or return no results headlessly."""
        if self._engine is None:
            outputs: List[RecognitionOutput] = []
            context.set("recognition_outputs", outputs)
            return outputs

        detection_output: Optional[DetectionOutput] = context.get("detection_output")
        if detection_output is None or detection_output.frame_reference is None:
            outputs = []
            context.set("recognition_outputs", outputs)
            return outputs

        config: Dict[str, Any] = context.get("config") or {}
        catalog_version = str(config.get("catalog_version", ""))
        top_k = int(config.get("recognition_top_k", 5))
        threshold = float(config.get("recognition_confidence_threshold", 0.5))
        inputs = [
            RecognitionInput(
                frame=detection_output.frame_reference,
                catalog_version=catalog_version,
                top_k=top_k,
                confidence_threshold=threshold,
                physical_type=self._physical_type_for(detected_object),
                region_of_interest=self._region_for(detected_object),
            )
            for detected_object in detection_output.detected_objects
        ]
        outputs = await self._engine.recognize_batch(inputs)
        context.set("recognition_outputs", outputs)
        return outputs

    @staticmethod
    def _physical_type_for(detected_object: DetectedObject) -> Optional[PhysicalObjectType]:
        try:
            return PhysicalObjectType(detected_object.class_name.upper())
        except ValueError:
            return None

    @staticmethod
    def _region_for(detected_object: DetectedObject) -> Optional[Dict[str, float]]:
        if len(detected_object.bounding_box) != 4:
            return None
        x, y, width, height = detected_object.bounding_box
        return {"x": x, "y": y, "width": width, "height": height}