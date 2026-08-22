"""Unit tests for the optional recognition pipeline step."""

from typing import Any, Dict, List
from uuid import uuid4

import pytest

from app.engines.detection.contracts.dto import DetectionOutput
from app.engines.recognition import IRecognitionEngine
from app.engines.recognition.contracts.dto import RecognitionInput, RecognitionOutput
from app.engines.shared.dto import DetectedObject, FrameReference
from app.engines.shared.vision_dto import IdentificationState, PhysicalObjectType
from app.pipelines.context import PipelineContext
from app.pipelines.sampling import FrameSamplingPolicy
from app.pipelines.steps import RecognitionStep

pytestmark = pytest.mark.unit


class RecordingRecognitionEngine(IRecognitionEngine):
    def __init__(self) -> None:
        self.inputs: List[RecognitionInput] = []

    async def initialize(self, config: Dict[str, Any]) -> None:
        pass

    async def start(self) -> None:
        pass

    async def stop(self) -> None:
        pass

    async def reset(self) -> None:
        pass

    async def configure(self, config: Dict[str, Any]) -> None:
        pass

    async def process(self, input_data: RecognitionInput) -> RecognitionOutput:
        return await self.recognize(input_data)

    @property
    def is_initialized(self) -> bool:
        return True

    @property
    def is_running(self) -> bool:
        return True

    @property
    def engine_id(self) -> str:
        return "recording-recognition-1"

    @property
    def engine_type(self) -> str:
        return "recognition"

    async def recognize(self, input_data: RecognitionInput) -> RecognitionOutput:
        self.inputs.append(input_data)
        return RecognitionOutput(
            request_id=input_data.request_id,
            identification_state=IdentificationState.UNKNOWN,
        )

    async def recognize_batch(
        self,
        input_data: List[RecognitionInput],
    ) -> List[RecognitionOutput]:
        return [await self.recognize(item) for item in input_data]


@pytest.mark.asyncio
async def test_recognition_step_maps_detection_regions_and_context_config() -> None:
    engine = RecordingRecognitionEngine()
    frame = FrameReference(frame_number=4)
    context = PipelineContext(
        initial_state={
            "detection_output": DetectionOutput(
                request_id=uuid4(),
                detected_objects=[
                    DetectedObject(
                        class_name="paca",
                        bounding_box=[1.0, 2.0, 3.0, 4.0],
                    )
                ],
                frame_reference=frame,
            ),
            "config": {
                "catalog_version": "catalog-v1",
                "recognition_top_k": 3,
                "recognition_confidence_threshold": 0.7,
            },
        }
    )

    outputs = await RecognitionStep(engine).run(context)

    assert len(outputs) == 1
    assert engine.inputs[0].catalog_version == "catalog-v1"
    assert engine.inputs[0].top_k == 3
    assert engine.inputs[0].physical_type is PhysicalObjectType.PACA
    assert engine.inputs[0].region_of_interest == {
        "x": 1.0,
        "y": 2.0,
        "width": 3.0,
        "height": 4.0,
    }


@pytest.mark.asyncio
async def test_recognition_step_without_engine_preserves_headless_mode() -> None:
    context = PipelineContext()

    outputs = await RecognitionStep().run(context)

    assert outputs == []
    assert context.get("recognition_outputs") == []


def test_sampling_policy_selects_detection_frames() -> None:
    policy = FrameSamplingPolicy(interval=3)

    assert [policy.should_detect(frame) for frame in range(6)] == [
        True,
        False,
        False,
        True,
        False,
        False,
    ]