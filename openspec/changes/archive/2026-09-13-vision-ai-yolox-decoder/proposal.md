## Why

The YOLOX-Nano integration already runs real ONNX inference (output `1x3549x85`), but `detect` returns an empty detection list because the decoder/postprocessing is still **PENDING** (flagged `metadata["decode"] == "pending"`). This change completes the existing integration by decoding the confirmed raw layout into the current `DetectionOutput`/`DetectedObject` contract, without inventing new architecture.

## What Changes

- Implement an isolated, testable YOLOX decoder: raw `1x3549x85` tensor → grid/stride bbox decoding → confidence (`objectness × class score`) → confidence filtering → class-aware NMS → `DetectedObject[]` (contract `[x, y, width, height]`).
- Decode semantics verified against the real artifact (`benchmarks/models/yolox_nano.onnx`, provenance v2: official Megvii YOLOX 0.1.1rc0): 3549 = 52²+26²+13² (strides 8/16/32), 85 = 4 bbox + objectness + 80 class scores; objectness and class scores already sigmoided, bbox as grid offsets / log-width-height.
- Wire the decoder into `YOLOXOnnxDetectionEngine.detect`: detections in the original frame coordinate system (shared letterbox geometry), `metadata["decode"]` becomes `"decoded"`, `get_supported_classes()` returns the 80 COCO labels, thresholds from existing `VISION_COMPUTE_CONFIDENCE_THRESHOLD` / `VISION_COMPUTE_NMS_THRESHOLD`.
- Tests: deterministic decoder unit matrix + model-runtime integration (real model → real inference → decoder → structurally valid detections, no precision claims) + updated engine tests.
- **No breaking changes** to `IDetectionEngine`, `DetectionInput`, `DetectionOutput`, `DetectedObject`, `BoundingBox`, `ComputeRuntimePort`, `DetectionStep`, `PipelineContext`. Headless runtime/fallback unchanged. No benchmark metric changes, no commits.

## Capabilities

### New Capabilities
<!-- None: this change completes the existing YOLOX integration instead of introducing new architecture. -->

### Modified Capabilities
- `yolox-detection-engine`: The requirement "Contract mapping with documented pending decoder" changes behavior — the decoder is now implemented (grid decode, objectness×class confidence, confidence filtering, class-aware NMS, coordinate clamping, original-frame mapping) instead of returning empty decode-pending results; class list is reported; thresholds remain configurable.

## Impact

- **Code**: new `app/engines/detection/onnx/decoder.py` (+ `__init__` exports); `YOLOXOnnxDetectionEngine.detect` and `get_supported_classes`; shared `letterbox_geometry` helper reused by preprocessing and the decoder for frame mapping.
- **Contracts**: reused as-is; errors reuse `DetectionProcessingException`/`DetectionInputException`. No new env vars (the `VISION_COMPUTE_*` group already has `confidence_threshold` and `nms_threshold`).
- **Tests**: `tests/unit/test_yolox_decoder.py`, updated `tests/unit/test_yolox_onnx_engine.py`, updated `tests/integration/test_onnx_model_runtime.py` (run decoder on real output). ~212+ tests expected to stay green; 1 skip (CUDA) unchanged.
- **Dependencies**: none new for production (decoder is numpy-only). `benchmarks/` metric history untouched.
- **Non-goals**: no DINOv2/embeddings/retrieval, no business-references mapping, no training, no Android, no precision validation without a real dataset.