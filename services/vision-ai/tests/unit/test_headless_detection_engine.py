"""Unit tests for the headless detection engine.

Verifies the engine satisfies the ``IDetectionEngine`` contract and the
IEngine lifecycle without requiring any ML runtime, always returning zero
detections.
"""

from __future__ import annotations

from uuid import uuid4

import pytest

from app.engines import IDetectionEngine
from app.engines.detection.contracts.dto import DetectionInput, DetectionOutput
from app.engines.detection.contracts.exceptions import DetectionInputException
from app.engines.detection.headless import HeadlessDetectionEngine
from app.engines.shared.dto import FrameReference

pytestmark = pytest.mark.unit


@pytest.fixture
def engine() -> HeadlessDetectionEngine:
    return HeadlessDetectionEngine()


def test_engine_satisfies_the_detection_contract(engine) -> None:
    assert isinstance(engine, IDetectionEngine)


@pytest.mark.asyncio
async def test_detect_returns_empty_output_echoing_request(engine) -> None:
    request_id = uuid4()
    frame = FrameReference(source_id="https://example.test/v.mp4", frame_number=1)

    output = await engine.detect(DetectionInput(request_id=request_id, frame=frame))

    assert isinstance(output, DetectionOutput)
    assert output.request_id == request_id
    assert output.detected_objects == []
    assert output.total_detections == 0
    assert output.frame_reference is frame
    assert output.model_version == "headless-0"
    assert output.success is True


@pytest.mark.asyncio
async def test_process_delegates_to_detect(engine) -> None:
    output = await engine.process(DetectionInput())
    assert output.detected_objects == []
    assert output.total_detections == 0


@pytest.mark.asyncio
async def test_detect_batch_returns_one_output_per_input(engine) -> None:
    inputs = [DetectionInput(), DetectionInput()]

    outputs = await engine.detect_batch(inputs)

    assert len(outputs) == 2
    assert all(isinstance(output, DetectionOutput) for output in outputs)
    assert all(output.detected_objects == [] for output in outputs)


@pytest.mark.asyncio
async def test_supported_classes_are_empty(engine) -> None:
    assert await engine.get_supported_classes() == []


@pytest.mark.asyncio
async def test_confidence_threshold_set_and_get(engine) -> None:
    await engine.set_confidence_threshold(0.7)
    assert await engine.get_confidence_threshold() == 0.7


@pytest.mark.asyncio
async def test_confidence_threshold_rejects_out_of_range(engine) -> None:
    with pytest.raises(DetectionInputException):
        await engine.set_confidence_threshold(1.5)


@pytest.mark.asyncio
async def test_lifecycle_and_identity(engine) -> None:
    assert engine.is_initialized is False
    assert engine.is_running is False

    await engine.initialize({})
    await engine.start()
    assert engine.is_initialized is True
    assert engine.is_running is True

    await engine.stop()
    assert engine.is_running is False
    assert engine.engine_id == "headless-detector-1"
    assert engine.engine_type == "detection"


@pytest.mark.asyncio
async def test_reset_restores_default_threshold(engine) -> None:
    await engine.set_confidence_threshold(0.9)
    await engine.reset()
    assert await engine.get_confidence_threshold() == 0.5


@pytest.mark.asyncio
async def test_configure_applies_threshold(engine) -> None:
    await engine.configure({"confidence_threshold": 0.8})
    assert await engine.get_confidence_threshold() == 0.8
