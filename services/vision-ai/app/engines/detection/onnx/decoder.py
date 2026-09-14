"""YOLOX raw-output decoder.

Decodes the official YOLOX-Nano ONNX output tensor ``(1, N, 85)`` into
``DetectedObject`` entries behind the existing detection contract.

Semantics verified against the real artifact
``benchmarks/models/yolox_nano.onnx`` (see ``benchmarks/models/provenance.yaml``
— official Megvii YOLOX 0.1.1rc0 export, Apache-2.0) and against the official
YOLOX ONNX runtime demo:

- ``N`` candidates = ``52^2 + 26^2 + 13^2`` = 3549 for a 416x416 input, one
  row per grid cell across the three FPN strides (8/16/32), rows ordered
  stride-major (stride-8 grid first), matching the official export layout.
- Per candidate: 4 bbox values (center-x/y offsets in cell units plus
  log width/height), 1 objectness and 80 COCO class scores. Objectness and
  class scores are already sigmoided (empirically verified to lie in
  [0, 1]); bbox values are decoded with ``(offset + grid) * stride`` and
  ``exp(offset) * stride``.

Final confidence is ``objectness * class_score``, filtering uses the
caller-provided thresholds, boxes are mapped from model input space back to
the original frame using the same letterbox geometry the engine applies
during preprocessing, and overlapping detections are suppressed with
class-aware NMS. Class ids/labels stay model-native and technology-neutral;
no business reference mapping is performed here.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from app.engines.detection.contracts.exceptions import DetectionProcessingException
from app.engines.shared.dto import DetectedObject

OBJECTNESS_CHANNEL: int = 4
YOLOX_BBOX_CHANNELS: int = 4
YOLOX_NUM_CLASSES: int = 80
YOLOX_CHANNELS_PER_CANDIDATE: int = YOLOX_NUM_CLASSES + 5
YOLOX_STRIDES: Tuple[int, int, int] = (8, 16, 32)
DEFAULT_INPUT_SIZE: Tuple[int, int] = (416, 416)

COCO_CLASSES: Tuple[str, ...] = (
    "person",
    "bicycle",
    "car",
    "motorcycle",
    "airplane",
    "bus",
    "train",
    "truck",
    "boat",
    "traffic light",
    "fire hydrant",
    "stop sign",
    "parking meter",
    "bench",
    "bird",
    "cat",
    "dog",
    "horse",
    "sheep",
    "cow",
    "elephant",
    "bear",
    "zebra",
    "giraffe",
    "backpack",
    "umbrella",
    "handbag",
    "tie",
    "suitcase",
    "frisbee",
    "skis",
    "snowboard",
    "sports ball",
    "kite",
    "baseball bat",
    "baseball glove",
    "skateboard",
    "surfboard",
    "tennis racket",
    "bottle",
    "wine glass",
    "cup",
    "fork",
    "knife",
    "spoon",
    "bowl",
    "banana",
    "apple",
    "sandwich",
    "orange",
    "broccoli",
    "carrot",
    "hot dog",
    "pizza",
    "donut",
    "cake",
    "chair",
    "couch",
    "potted plant",
    "bed",
    "dining table",
    "toilet",
    "tv",
    "laptop",
    "mouse",
    "remote",
    "keyboard",
    "cell phone",
    "microwave",
    "oven",
    "toaster",
    "sink",
    "refrigerator",
    "book",
    "clock",
    "vase",
    "scissors",
    "teddy bear",
    "hair drier",
    "toothbrush",
)

_np: Any = None


def _get_np() -> Any:
    """Lazily import ``numpy`` once, keeping decoder imports backend-free."""
    global _np
    if _np is None:
        import numpy as np

        _np = np
    return _np


def letterbox_geometry(
    image_size: Tuple[int, int],
    target_size: Tuple[int, int],
) -> Dict[str, Any]:
    """Return the letterbox parameters that fit ``image_size`` into ``target_size``.

    Mirrors the engine preprocessing (aspect-preserving resize plus center
    gray pad) so the decoder can invert the transform with the exact same
    scale and offsets used when building the model input tensor.
    """
    width, height = image_size
    target_w, target_h = target_size
    scale = min(target_w / width, target_h / height)
    new_w = max(1, int(round(width * scale)))
    new_h = max(1, int(round(height * scale)))
    pad_x = (target_w - new_w) // 2
    pad_y = (target_h - new_h) // 2
    return {
        "scale": float(scale),
        "new_width": new_w,
        "new_height": new_h,
        "pad_x": pad_x,
        "pad_y": pad_y,
    }


def _validate_raw(raw_output: Any, input_size: Tuple[int, int]) -> Any:
    """Validate the raw tensor layout and return a 2D (N, 85) float array."""
    np = _get_np()
    tensor = np.asarray(raw_output, dtype=np.float32)
    if tensor.ndim == 3:
        if tensor.shape[0] != 1:
            raise DetectionProcessingException(
                message=(
                    "YOLOX decode input must have batch size 1, "
                    f"got {tensor.shape[0]}"
                ),
                details={"raw_shape": [int(v) for v in tensor.shape]},
            )
        tensor = tensor[0]
    if tensor.ndim != 2:
        raise DetectionProcessingException(
            message=(
                "YOLOX decode input must be a 2D candidate tensor "
                f"(N, {YOLOX_CHANNELS_PER_CANDIDATE}), got shape "
                f"{list(tensor.shape)}"
            ),
            details={"raw_shape": [int(v) for v in tensor.shape]},
        )
    if tensor.shape[1] != YOLOX_CHANNELS_PER_CANDIDATE:
        raise DetectionProcessingException(
            message=(
                "YOLOX decode input has an incompatible per-candidate channel "
                f"count {tensor.shape[1]} (expected "
                f"{YOLOX_CHANNELS_PER_CANDIDATE})"
            ),
            details={"raw_shape": [int(v) for v in tensor.shape]},
        )
    expected_count = sum((int(input_size[1]) // stride) ** 2 for stride in YOLOX_STRIDES)
    if tensor.shape[0] != expected_count:
        raise DetectionProcessingException(
            message=(
                "YOLOX decode input has an incompatible candidate count "
                f"{tensor.shape[0]} for input {input_size} (expected "
                f"{expected_count})"
            ),
            details={"raw_shape": [int(v) for v in tensor.shape]},
        )
    return tensor


def _grid_offsets(candidate_count: int, input_h: int) -> Tuple[Any, Any, Any]:
    """Per-row stride and grid cell coordinates for the official row layout."""
    np = _get_np()
    row_stride = np.empty(candidate_count, dtype=np.float32)
    grid_x = np.empty(candidate_count, dtype=np.float32)
    grid_y = np.empty(candidate_count, dtype=np.float32)
    start = 0
    for stride in YOLOX_STRIDES:
        grid_size = input_h // stride
        count = grid_size * grid_size
        gy, gx = np.divmod(np.arange(count, dtype=np.int64), grid_size)
        row_stride[start : start + count] = stride
        grid_x[start : start + count] = gx
        grid_y[start : start + count] = gy
        start += count
    return row_stride, grid_x, grid_y


def _decode_candidates(tensor: Any, input_h: int) -> Tuple[Any, Any, Any, Any, Any]:
    """Decode bbox values from grid offsets into x1/y1/x2/y2 model-space boxes."""
    np = _get_np()
    count = tensor.shape[0]
    row_stride, grid_x, grid_y = _grid_offsets(count, input_h)
    center_x = (tensor[:, 0] + grid_x) * row_stride
    center_y = (tensor[:, 1] + grid_y) * row_stride
    width = np.exp(tensor[:, 2]) * row_stride
    height = np.exp(tensor[:, 3]) * row_stride
    x1 = center_x - width * 0.5
    y1 = center_y - height * 0.5
    x2 = center_x + width * 0.5
    y2 = center_y + height * 0.5
    finite = np.isfinite(x1) & np.isfinite(y1) & np.isfinite(x2) & np.isfinite(y2)
    return x1, y1, x2, y2, finite


def _inner_iou(
    x1k: float,
    y1k: float,
    x2k: float,
    y2k: float,
    area_k: float,
    x1o: float,
    y1o: float,
    x2o: float,
    y2o: float,
    area_o: float,
) -> float:
    """IoU between two boxes given in x1/y1/x2/y2 form."""
    ix1 = max(x1k, x1o)
    iy1 = max(y1k, y1o)
    ix2 = min(x2k, x2o)
    iy2 = min(y2k, y2o)
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    union = area_k + area_o - inter
    return inter / union if union > 0 else 0.0


def _nms_class_aware(
    boxes: Any,
    scores: Any,
    class_ids: Any,
    iou_threshold: float,
) -> Any:
    """Greedy class-aware NMS over boxes already sorted by descending score."""
    np = _get_np()
    count = boxes.shape[0]
    if count == 0:
        return np.empty(0, dtype=np.int64)
    x1, y1 = boxes[:, 0], boxes[:, 1]
    x2, y2 = boxes[:, 2], boxes[:, 3]
    areas = np.maximum(0.0, x2 - x1) * np.maximum(0.0, y2 - y1)
    keep: List[int] = []
    for class_id in np.unique(class_ids):
        indices = np.where(class_ids == class_id)[0]
        class_keep: List[int] = []
        for i in indices:
            i_index = int(i)
            if any(
                _inner_iou(
                    float(x1[i_index]),
                    float(y1[i_index]),
                    float(x2[i_index]),
                    float(y2[i_index]),
                    float(areas[i_index]),
                    float(x1[j]),
                    float(y1[j]),
                    float(x2[j]),
                    float(y2[j]),
                    float(areas[j]),
                )
                > iou_threshold
                for j in class_keep
            ):
                continue
            class_keep.append(i_index)
        keep.extend(class_keep)
    return np.asarray(keep, dtype=np.int64)


def _map_boxes_to_frame(
    boxes: Any,
    frame_size: Tuple[int, int],
    input_size: Tuple[int, int],
) -> Any:
    """Invert the letterbox transform and clamp boxes to the frame bounds."""
    np = _get_np()
    geometry = letterbox_geometry(frame_size, input_size)
    scale = geometry["scale"]
    pad_x = geometry["pad_x"]
    pad_y = geometry["pad_y"]
    frame_w, frame_h = frame_size
    out = np.empty_like(boxes)
    out[:, 0] = np.clip((boxes[:, 0] - pad_x) / scale, 0.0, frame_w)
    out[:, 1] = np.clip((boxes[:, 1] - pad_y) / scale, 0.0, frame_h)
    out[:, 2] = np.clip((boxes[:, 2] - pad_x) / scale, 0.0, frame_w)
    out[:, 3] = np.clip((boxes[:, 3] - pad_y) / scale, 0.0, frame_h)
    return out


def _assemble_objects(
    boxes: Any,
    scores: Any,
    class_ids: Any,
    class_names: Sequence[str],
) -> List[DetectedObject]:
    """Build contract ``DetectedObject`` entries (bounding_box as xywh)."""
    objects: List[DetectedObject] = []
    for i in range(boxes.shape[0]):
        width = float(boxes[i, 2] - boxes[i, 0])
        height = float(boxes[i, 3] - boxes[i, 1])
        if width <= 0.0 or height <= 0.0:
            continue
        class_id = int(class_ids[i])
        name = class_names[class_id] if 0 <= class_id < len(class_names) else ""
        objects.append(
            DetectedObject(
                class_id=class_id,
                class_name=name,
                confidence=float(scores[i]),
                bounding_box=[float(boxes[i, 0]), float(boxes[i, 1]), width, height],
            )
        )
    return objects


def decode_yolox_output(
    raw_output: Any,
    *,
    input_size: Tuple[int, int] = DEFAULT_INPUT_SIZE,
    frame_size: Tuple[int, int],
    confidence_threshold: float = 0.5,
    nms_threshold: float = 0.4,
    class_filter: Optional[Sequence[str]] = None,
    max_detections: int = 100,
    class_names: Optional[Sequence[str]] = None,
) -> Tuple[List[DetectedObject], int]:
    """Decode a raw YOLOX tensor into contract detections.

    Args:
        raw_output: The ONNX output tensor, ``(1, N, 85)`` or ``(N, 85)``.
        input_size: Model input size as ``(width, height)``.
        frame_size: Original frame size as ``(width, height)``.
        confidence_threshold: Minimum final confidence.
        nms_threshold: IoU threshold for class-aware NMS.
        class_filter: Optional class names to keep.
        max_detections: Maximum number of detections to return.
        class_names: Label list; defaults to the 80 COCO labels.

    Returns:
        A tuple of ``(detected_objects, candidate_count)`` where
        ``candidate_count`` is the number of candidates that passed
        confidence and class filtering before suppression.

    Raises:
        DetectionProcessingException: If the raw layout is incompatible.
    """
    np = _get_np()
    names = list(COCO_CLASSES if class_names is None else class_names)
    tensor = _validate_raw(raw_output, input_size)
    input_h = int(input_size[1])
    x1, y1, x2, y2, finite = _decode_candidates(tensor, input_h)

    objectness = tensor[:, OBJECTNESS_CHANNEL]
    class_scores = tensor[
        :, YOLOX_BBOX_CHANNELS + 1 : YOLOX_CHANNELS_PER_CANDIDATE
    ]
    score_matrix = class_scores * objectness[:, None]
    kept = finite[:, None] & (score_matrix > confidence_threshold)
    rows, class_ids = np.nonzero(kept)
    if rows.size == 0:
        return [], 0

    allowed: Optional[List[int]] = None
    if class_filter:
        filter_names = set(class_filter)
        allowed = [i for i, name in enumerate(names) if name in filter_names]
        if not allowed:
            return [], 0
        keep_mask = np.isin(class_ids, allowed)
        rows = rows[keep_mask]
        class_ids = class_ids[keep_mask]
        if rows.size == 0:
            return [], 0

    boxes = np.concatenate(
        [
            x1[rows, None],
            y1[rows, None],
            x2[rows, None],
            y2[rows, None],
        ],
        axis=1,
    )
    scores = score_matrix[rows, class_ids].astype(np.float32)
    order = np.argsort(-scores, kind="stable")
    boxes = boxes[order]
    scores = scores[order]
    class_ids = class_ids[order]
    candidate_count = int(boxes.shape[0])

    if boxes.shape[0]:
        keep = _nms_class_aware(boxes, scores, class_ids, nms_threshold)
        boxes = boxes[keep]
        scores = scores[keep]
        class_ids = class_ids[keep]
        cap = max(0, int(max_detections))
        boxes = boxes[:cap]
        scores = scores[:cap]
        class_ids = class_ids[:cap]
        if boxes.shape[0]:
            frame_boxes = _map_boxes_to_frame(boxes, frame_size, input_size)
            detected_objects = _assemble_objects(frame_boxes, scores, class_ids, names)
            return detected_objects, candidate_count

    return [], candidate_count