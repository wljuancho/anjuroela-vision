"""Unit tests for the isolated ``decode_yolox_output`` decoder.

All cases run on synthetic raw tensors (no backend required): layout
validation, grid/stride bbox decode, objectness x class confidence, threshold
and class filtering, max detections, xywh contract shape, letterbox-inverse
mapping to the original frame, clamping, NaN/Inf rejection, class-aware NMS
(including the cross-class and IoU-threshold variants), determinism, empty
results, and technology-neutral class labels.
"""

from __future__ import annotations

import numpy as np
import pytest

from app.engines.detection.contracts.exceptions import DetectionProcessingException
from app.engines.detection.onnx.decoder import (
    COCO_CLASSES,
    YOLOX_CHANNELS_PER_CANDIDATE,
    decode_yolox_output,
)

pytestmark = pytest.mark.unit

INPUT_SIZE = (416, 416)
CANVAS = (416, 416)


def _empty_raw(rows: int = 3549) -> np.ndarray:
    return np.zeros((1, rows, YOLOX_CHANNELS_PER_CANDIDATE), dtype=np.float32)


def _row_index(stride: int, gy: int, gx: int, input_size=INPUT_SIZE) -> int:
    plane_start = {8: 0, 16: 52 * 52, 32: 52 * 52 + 26 * 26}[stride]
    grid = input_size[1] // stride
    return plane_start + gy * grid + gx


def _place(
    raw: np.ndarray,
    stride: int,
    gy: int,
    gx: int,
    *,
    cx_off: float = 0.5,
    cy_off: float = 0.5,
    w_log: float = float(np.log(40.0 / 8.0)),
    h_log: float = float(np.log(40.0 / 8.0)),
    objective: float = 0.9,
    class_id: int = 0,
    class_score: float = 1.0,
) -> np.ndarray:
    row = _row_index(stride, gy, gx)
    raw[0, row, 0] = cx_off
    raw[0, row, 1] = cy_off
    raw[0, row, 2] = w_log
    raw[0, row, 3] = h_log
    raw[0, row, 4] = objective
    raw[0, row, 5 + class_id] = class_score
    return raw


def _decode(raw: np.ndarray, **kwargs):
    defaults = {"input_size": INPUT_SIZE, "frame_size": CANVAS}
    defaults.update(kwargs)
    return decode_yolox_output(raw, **defaults)


class TestRawLayout:
    def test_wrong_channel_count_raises(self) -> None:
        with pytest.raises(DetectionProcessingException):
            _decode(np.zeros((1, 3549, YOLOX_CHANNELS_PER_CANDIDATE - 1), dtype=np.float32))

    def test_wrong_candidate_count_raises(self) -> None:
        with pytest.raises(DetectionProcessingException):
            _decode(np.zeros((1, 3500, YOLOX_CHANNELS_PER_CANDIDATE), dtype=np.float32))

    def test_batch_size_greater_than_one_raises(self) -> None:
        with pytest.raises(DetectionProcessingException):
            _decode(np.zeros((2, 3549, YOLOX_CHANNELS_PER_CANDIDATE), dtype=np.float32))


class TestDecode:
    def test_grid_decode_returns_contract_detection(self) -> None:
        raw = _place(_empty_raw(), stride=8, gy=10, gx=9, cx_off=0.1, cy_off=0.2, w_log=np.log(4), h_log=np.log(2))
        objects, count = _decode(raw, confidence_threshold=0.5)
        assert count == 1
        assert len(objects) == 1
        obj = objects[0]
        assert obj.class_id == 0
        assert obj.class_name == "person"
        assert obj.confidence == pytest.approx(0.9)
        assert obj.attributes == {}
        cx, cy, w, h = (9.0 + 0.1) * 8, (10.0 + 0.2) * 8, 32.0, 16.0
        assert obj.bounding_box == pytest.approx([cx - w / 2, cy - h / 2, w, h])

    def test_confidence_is_objectness_times_class_score(self) -> None:
        raw = _place(_empty_raw(), 8, 10, 9, objective=0.75, class_score=0.8)
        objects, _ = _decode(raw, confidence_threshold=0.1)
        assert objects[0].confidence == pytest.approx(0.6)

    def test_confidence_threshold_filters_candidates(self) -> None:
        raw = _place(_empty_raw(), 8, 10, 9, objective=0.9, class_score=0.5)
        objects, count = _decode(raw, confidence_threshold=0.5)
        assert objects == [] and count == 0
        objects, count = _decode(raw, confidence_threshold=0.4)
        assert len(objects) == 1 and count == 1

    def test_class_filter_is_honored(self) -> None:
        raw = _empty_raw()
        _place(raw, 8, 10, 9, class_id=0, objective=0.9)
        _place(raw, 8, 10, 10, class_id=1, objective=0.9)
        objects, count = _decode(raw, class_filter=["bicycle"])
        assert count == 1
        assert objects[0].class_name == "bicycle"
        assert objects[0].class_id == 1

    def test_max_detections_is_honored(self) -> None:
        raw = _empty_raw()
        for offset in range(3):
            _place(raw, 8, 10 + offset, 9, cx_off=0.5 * (offset + 1))
        objects, count = _decode(raw, max_detections=2)
        assert count == 3
        assert len(objects) == 2

    def test_bounding_box_is_xywh(self) -> None:
        raw = _place(_empty_raw(), 8, 10, 9)
        objects, _ = _decode(raw)
        obj = objects[0]
        assert len(obj.bounding_box) == 4
        x, y, w, h = obj.bounding_box
        assert 0.0 <= x <= 416.0
        assert 0.0 <= y <= 416.0
        assert w > 0.0 and h > 0.0

    def test_coordinates_map_to_original_frame(self) -> None:
        frame = (640, 360)
        raw = _place(_empty_raw(), 8, 20, 20, cx_off=0.5, cy_off=0.5)
        objects, _ = _decode(raw, frame_size=frame)
        assert len(objects) == 1
        x, y, w, h = objects[0].bounding_box
        assert x == pytest.approx((144 - 0) / 0.65)
        assert y == pytest.approx((144 - 91) / 0.65)
        assert w == pytest.approx(40 / 0.65)
        assert h == pytest.approx(40 / 0.65)

    def test_out_of_frame_values_are_clamped(self) -> None:
        frame = (640, 360)
        raw = _place(_empty_raw(), 8, 20, 0, w_log=np.log(800), h_log=np.log(800))
        objects, _ = _decode(raw, frame_size=frame)
        assert len(objects) == 1
        x, y, w, h = objects[0].bounding_box
        assert x == 0.0
        assert w == pytest.approx(640.0, abs=1e-3)
        assert y >= 0.0 and y + h <= 360.0 + 1e-3

    def test_nan_inf_candidates_are_dropped(self) -> None:
        raw = _empty_raw()
        _place(raw, 8, 10, 9)
        row = _row_index(8, 10, 10)
        raw[0, row, 2] = np.inf
        raw[0, row, 4] = 0.9
        raw[0, row, 5] = 1.0
        objects, count = _decode(raw)
        assert count == 1
        assert len(objects) == 1
        assert objects[0].bounding_box[0] != 0.0


class TestNMS:
    def _overlapping_pair(self, class_b: int = 0, score_b: float = 0.7):
        raw = _empty_raw()
        _place(raw, 8, 10, 10, cx_off=0.2, cy_off=0.2, objective=0.9, class_score=0.9, class_id=0)
        _place(raw, 8, 10, 11, cx_off=0.2, cy_off=0.2, objective=score_b, class_id=class_b)
        return raw

    def test_same_class_duplicates_are_suppressed(self) -> None:
        objects, count = _decode(self._overlapping_pair())
        assert count == 2
        assert len(objects) == 1
        assert objects[0].confidence == pytest.approx(0.81)

    def test_different_classes_overlapping_are_kept(self) -> None:
        objects, _ = _decode(self._overlapping_pair(class_b=1))
        assert {o.class_id for o in objects} == {0, 1}
        assert len(objects) == 2

    def test_iou_threshold_is_configurable(self) -> None:
        raw = self._overlapping_pair()
        objects_tight, _ = _decode(raw, nms_threshold=0.4)
        objects_loose, _ = _decode(raw, nms_threshold=0.99)
        assert len(objects_tight) == 1
        assert len(objects_loose) == 2


class TestRobustness:
    def test_deterministic_same_input_same_output(self) -> None:
        raw = _place(_empty_raw(), 8, 10, 9, class_id=2)
        first, _ = _decode(raw)
        second, _ = _decode(raw)
        assert [(o.class_id, o.confidence, tuple(o.bounding_box)) for o in first] == [
            (o.class_id, o.confidence, tuple(o.bounding_box)) for o in second
        ]

    def test_all_filtered_returns_empty_success(self) -> None:
        objects, count = _decode(_empty_raw())
        assert objects == [] and count == 0

    def test_wrong_layout_raises_typed_error(self) -> None:
        with pytest.raises(DetectionProcessingException):
            _decode(np.zeros((1, 3549, 84), dtype=np.float32))

    def test_classes_are_technology_neutral(self) -> None:
        raw = _place(_empty_raw(), 8, 10, 9, class_id=0)
        objects, _ = _decode(raw)
        assert objects[0].class_name == "person"
        assert len(COCO_CLASSES) == 80
        assert objects[0].class_name in COCO_CLASSES