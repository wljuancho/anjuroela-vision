"""ONNX Runtime-based detection engine package.

Real ``IDetectionEngine`` implementations that run an actual inference
backend (default: ONNX Runtime through ``OnnxRuntimeComputeRuntimeAdapter``)
instead of returning stub results.
"""

from .yolox_onnx_engine import (
    LETTERBOX_FILL,
    YOLOXOnnxDetectionEngine,
    preprocess_frame,
)

__all__ = ["LETTERBOX_FILL", "YOLOXOnnxDetectionEngine", "preprocess_frame"]