"""Unit tests for ``YOLOXOnnxDetectionEngine`` against an in-process fake port.

The fake ``ComputeRuntimePort`` mirrors the existing in-process pattern in
``tests/adapters/compute_runtime.py``: no real backend is required. Coverage:
preprocessing numerics, the decoded-detections contract, threshold handling,
missing-frame_data error, batch processing, lifecycle, and adapter failure
mapping.
"""

from __future__ import annotations

import numpy as np
import pytest

from app.adapters import (
    InferenceError,
    ModelNotFoundError,
    OnnxRuntimeComputeRuntimeAdapter,
)
from app.engines.detection.contracts.dto import DetectionInput
from app.engines.detection.contracts.exceptions import (
    DetectionInputException,
    DetectionModelNotFoundException,
    DetectionProcessingException,
)
from app.engines.detection.onnx import (
    LETTERBOX_FILL,
    YOLOXOnnxDetectionEngine,
    preprocess_frame,
)
from app.engines.shared.dto import FrameReference

pytestmark = pytest.mark.unit


class FakeComputeRuntime:
    """In-process ``ComputeRuntimePort`` returning a fake raw YOLOX tensor."""

    def __init__(self, raw=None) -> None:
        self._raw = raw if raw is not None else np.zeros((1, 3549, 85), dtype=np.float32)
        self.device_type = "cpu"
        self.available_device = "cpu:0"
        self.supported_precision = ["fp32"]
        self.loaded: list = []
        self.released: list = []
        self.calls: list = []
        self.infer_error: BaseException | None = None

    async def load_model(self, model_id: str, model_path: str, options=None) -> str:
        self.loaded.append(model_path)
        return f"handle-{len(self.loaded)}"

    async def infer(self, model_handle: str, input_data, params=None):
        self.calls.append((model_handle, input_data, params))
        if self.infer_error is not None:
            raise self.infer_error
        return [self._raw]

    async def release_model(self, model_handle: str) -> None:
        self.released.append(model_handle)


def _engine(fake: FakeComputeRuntime, **kwargs) -> YOLOXOnnxDetectionEngine:
    return YOLOXOnnxDetectionEngine(
        model_path="benchmarks/models/yolox_nano.onnx",
        compute_runtime=fake,
        **kwargs,
    )


def _frame(width: int, height: int, value: int = 128) -> bytes:
    return bytes([value]) * (width * height * 3)


def _input(request_id: str = "req-1", *, frame_data=None, frame=None, **kwargs) -> DetectionInput:
    return DetectionInput(
        request_id=request_id,
        frame=frame or FrameReference(width=16, height=16, frame_number=0),
        frame_data=frame_data,
        **kwargs,
    )


def _raw_with_candidate() -> np.ndarray:
    """A real-shaped raw tensor with one strong candidate at grid cell (20, 20)."""
    raw = np.zeros((1, 3549, 85), dtype=np.float32)
    row = 20 * 52 + 20
    raw[0, row, 0] = 0.5
    raw[0, row, 1] = 0.5
    raw[0, row, 2] = float(np.log(40.0 / 8.0))
    raw[0, row, 3] = float(np.log(40.0 / 8.0))
    raw[0, row, 4] = 0.9
    raw[0, row, 5] = 1.0
    return raw


class TestPreprocessing:
    def test_exact_size_frame_normalized_and_reordered(self) -> None:
        size = 16
        data = np.arange(size * size * 3, dtype=np.uint8).tobytes()
        tensor = preprocess_frame(data, size, size, (416, 416))
        assert tensor.shape == (1, 3, 416, 416)
        assert tensor.dtype == np.float32
        assert np.all((tensor >= 0.0) & (tensor <= 1.0))

    def test_solid_color_frame_preserves_pixel_value(self) -> None:
        data = _frame(8, 8, value=100)
        tensor = preprocess_frame(data, 8, 8, (416, 416))
        assert np.allclose(tensor, 100 / 255.0, atol=0.01)

    def test_letterbox_pads_wide_frame_with_gray_fill(self) -> None:
        height, width = 8, 16
        data = _frame(width, height, value=255)
        tensor = preprocess_frame(data, width, height, (416, 416))
        channel = tensor[0]
        top = channel[:, :, 0]
        pad_fill = LETTERBOX_FILL / 255.0
        assert np.isclose(top[0, 0], pad_fill)
        assert np.isclose(top[-1, -1], pad_fill)
        assert np.any(np.isclose(top, 1.0))

    def test_rejects_invalid_inputs(self) -> None:
        with pytest.raises(ValueError):
            preprocess_frame(b"", 16, 16, (416, 416))
        with pytest.raises(ValueError):
            preprocess_frame(b"\x00" * (16 * 16 * 3 - 1), 16, 16, (416, 416))
        with pytest.raises(ValueError):
            preprocess_frame(b"\x00" * 12, 4, 0, (416, 416))


class TestEngineContract:
    pytestmark = pytest.mark.asyncio

    async def test_engine_id_and_type(self) -> None:
        engine = YOLOXOnnxDetectionEngine()
        assert engine.engine_id == "yolox-onnx-detector-1"
        assert engine.engine_type == "detection"

    async def test_ready_false_when_model_not_loaded(self) -> None:
        engine = YOLOXOnnxDetectionEngine()
        assert isinstance(engine._compute, OnnxRuntimeComputeRuntimeAdapter)
        assert not engine.ready
        assert engine.load_error is not None

    async def test_ready_after_initialize_through_fake(self) -> None:
        fake = FakeComputeRuntime()
        engine = _engine(fake)
        assert not engine.ready
        await engine.initialize({})
        assert engine.ready
        assert fake.loaded == ["benchmarks/models/yolox_nano.onnx"]

    async def test_start_is_idempotent_and_stop_releases(self) -> None:
        fake = FakeComputeRuntime()
        engine = _engine(fake)
        await engine.start()
        assert engine.is_running
        await engine.start()
        await engine.stop()
        assert not engine.is_running
        assert len(fake.released) == 1

    async def test_detect_requires_frame_data(self) -> None:
        fake = FakeComputeRuntime()
        engine = _engine(fake)
        await engine.initialize({})
        with pytest.raises(DetectionInputException, match="frame_data"):
            await engine.detect(_input(frame_data=None))

    async def test_detect_requires_frame_dimensions(self) -> None:
        fake = FakeComputeRuntime()
        engine = _engine(fake)
        await engine.initialize({})
        frame = FrameReference(width=0, height=0, frame_number=0)
        with pytest.raises(DetectionInputException):
            await engine.detect(
                _input(frame=frame, frame_data=bytes(48))
            )

    async def test_detect_zero_candidates_returns_empty_decoded(self) -> None:
        fake = FakeComputeRuntime()
        engine = _engine(fake)
        await engine.initialize({})
        result = await engine.detect(_input(frame_data=_frame(16, 16)))
        assert result.detected_objects == []
        assert result.total_detections == 0
        assert result.model_version == "yolox-nano"
        assert result.metadata["decode"] == "decoded"
        assert result.frame_reference.width == 16
        assert len(fake.calls) == 1

    async def test_detect_decodes_candidates_into_contract(self) -> None:
        fake = FakeComputeRuntime(raw=_raw_with_candidate())
        engine = _engine(fake)
        await engine.initialize({})
        result = await engine.detect(_input(frame_data=_frame(16, 16)))
        assert result.metadata["decode"] == "decoded"
        assert result.total_detections == 1
        assert len(result.detected_objects) == 1
        obj = result.detected_objects[0]
        assert obj.class_id == 0
        assert obj.class_name == "person"
        assert obj.confidence == pytest.approx(0.9)
        x, y, w, h = obj.bounding_box
        assert x == pytest.approx((144 - 0) / 26)
        assert y == pytest.approx((144 - 0) / 26)
        assert 0 <= x <= 16 and 0 <= y <= 16
        assert w > 0 and h > 0

    async def test_detect_batch_produces_one_output_per_input(self) -> None:
        fake = FakeComputeRuntime()
        engine = _engine(fake)
        await engine.initialize({})
        results = await engine.detect_batch(
            [_input("a", frame_data=_frame(16, 16)), _input("b", frame_data=_frame(16, 16))]
        )
        assert len(results) == 2
        assert {r.request_id for r in results} == {"a", "b"}

    async def test_invalid_threshold_raises_input_error(self) -> None:
        fake = FakeComputeRuntime()
        engine = _engine(fake)
        await engine.initialize({})
        with pytest.raises(DetectionInputException):
            await engine.detect(_input(frame_data=_frame(16, 16), confidence_threshold=1.5))

    async def test_threshold_get_set(self) -> None:
        fake = FakeComputeRuntime()
        engine = _engine(fake)
        assert await engine.get_confidence_threshold() == 0.5
        await engine.set_confidence_threshold(0.25)
        assert await engine.get_confidence_threshold() == 0.25
        with pytest.raises(DetectionInputException):
            await engine.set_confidence_threshold(-0.1)

    async def test_supported_classes_return_model_labels(self) -> None:
        engine = _engine(FakeComputeRuntime())
        classes = await engine.get_supported_classes()
        assert len(classes) == 80
        assert classes[0] == "person"
        assert "bicycle" in classes


class TestFailureMapping:
    pytestmark = pytest.mark.asyncio

    async def test_model_not_found_maps_to_contract(self) -> None:
        fake = FakeComputeRuntime()
        fake.infer_error = ModelNotFoundError("nope.onnx")
        engine = _engine(fake)
        await engine.initialize({})
        with pytest.raises(DetectionModelNotFoundException):
            await engine.detect(_input(frame_data=_frame(16, 16)))

    async def test_runtime_failure_maps_to_processing_error(self) -> None:
        fake = FakeComputeRuntime()
        fake.infer_error = InferenceError("handle-1", RuntimeError("boom"))
        engine = _engine(fake)
        await engine.initialize({})
        with pytest.raises(DetectionProcessingException):
            await engine.detect(_input(frame_data=_frame(16, 16)))

    async def test_unloaded_engine_raises_processing_error(self) -> None:
        engine = YOLOXOnnxDetectionEngine()
        with pytest.raises((DetectionProcessingException, DetectionModelNotFoundException)):
            await engine.detect(_input(frame_data=_frame(16, 16)))