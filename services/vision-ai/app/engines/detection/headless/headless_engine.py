"""Headless detection engine implementation.

Satisfies the full ``IDetectionEngine`` contract with no external
dependencies: ``detect`` and ``detect_batch`` return empty outputs and
``get_supported_classes`` reports no classes. The engine still tracks the
IEngine lifecycle state so the runtime coordinator can start and stop it
like any other engine.
"""

from __future__ import annotations

from typing import Any, Dict, List

from app.engines.detection import IDetectionEngine
from app.engines.detection.contracts.dto import DetectionInput, DetectionOutput
from app.engines.detection.contracts.exceptions import DetectionInputException


class HeadlessDetectionEngine(IDetectionEngine):
    """Detection engine stub returning zero detections."""

    MODEL_VERSION = "headless-0"
    DEFAULT_THRESHOLD = 0.5

    def __init__(self) -> None:
        self._initialized = False
        self._running = False
        self._threshold = self.DEFAULT_THRESHOLD

    async def initialize(self, config: Dict[str, Any]) -> None:
        self._initialized = True

    async def start(self) -> None:
        self._running = True

    async def process(self, input_data: DetectionInput) -> DetectionOutput:
        return await self.detect(input_data)

    async def stop(self) -> None:
        self._running = False

    async def reset(self) -> None:
        self._threshold = self.DEFAULT_THRESHOLD

    async def configure(self, config: Dict[str, Any]) -> None:
        threshold = config.get("confidence_threshold")
        if threshold is not None:
            await self.set_confidence_threshold(float(threshold))

    @property
    def is_initialized(self) -> bool:
        return self._initialized

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def engine_id(self) -> str:
        return "headless-detector-1"

    @property
    def engine_type(self) -> str:
        return "detection"

    async def detect(self, input_data: DetectionInput) -> DetectionOutput:
        """Return an empty detection output echoing the request identifier."""
        return DetectionOutput(
            request_id=input_data.request_id,
            detected_objects=[],
            total_detections=0,
            frame_reference=input_data.frame,
            model_version=self.MODEL_VERSION,
        )

    async def detect_batch(
        self,
        input_data: List[DetectionInput],
    ) -> List[DetectionOutput]:
        return [await self.detect(item) for item in input_data]

    async def get_supported_classes(self) -> List[str]:
        return []

    async def set_confidence_threshold(self, threshold: float) -> None:
        if not 0.0 <= threshold <= 1.0:
            raise DetectionInputException(
                message=f"Invalid confidence threshold: {threshold}",
                engine_id=self.engine_id,
            )
        self._threshold = threshold

    async def get_confidence_threshold(self) -> float:
        return self._threshold
