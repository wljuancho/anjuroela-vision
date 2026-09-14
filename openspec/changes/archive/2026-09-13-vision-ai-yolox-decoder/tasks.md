## Tasks

### Verify assumptions against the real artifact
- [x] Re-run the temporary probe against `benchmarks/models/yolox_nano.onnx` (prod venv) to re-confirm: coords ∈ grid-space, objectness and class scores in [0,1]; record the confirmed constants (80 classes, strides 8/16/32, 3549 = 2704+676+169) in the decoder module with a reference to `benchmarks/models/provenance.yaml`. If the artifact contradicts these assumptions, STOP and document before implementing.
- [x] Re-read `app/engines/shared/dto.py`, `app/engines/detection/contracts/dto/detection_dto.py`, and `app/engines/detection/contracts/interfaces/detection_engine.py`; if any contract blocks the decoder without breaking changes, STOP and document (do NOT break the contracts).

### Decoder module (isolated, numpy-only)
- [x] Extract shared `letterbox_geometry` helper in the detection onnx module so preprocessing and the decoder use the same scale/offset; keep `YOLOXOnnxDetectionEngine.preprocess_frame` behavior identical.
- [x] Implement grid/stride enumeration (`decode_yolox_output` preamble) over 2704+676+169 cells.
- [x] Implement bbox core decode: center `(cx + grid) * stride`, size `exp(w/h) * stride` → x1y1x2y2 in model input space.
- [x] Implement confidence = objectness × class score; apply confidence threshold (VISION_COMPUTE_CONFIDENCE_THRESHOLD) and class filter from `DetectionInput`.
- [x] Implement coordinate mapping to the original frame via letterbox inverse; clamp to frame bounds, order corners (x1≤x2, y1≤y2), drop NaN/Inf.
- [x] Implement class-aware NMS (numpy, deterministic) with IoU threshold from VISION_COMPUTE_NMS_THRESHOLD and `max_detections` cap.
- [x] Assemble `DetectedObject` entries: `bounding_box=[x,y,width,height]`, `confidence`, `class_id`, `class_name` (COCO labels); no business references.
- [x] Raise existing `DetectionProcessingException` (no new duplicate exceptions) for incompatible raw layouts (unexpected per-candidate length or class count).

### Wire into YOLOXOnnxDetectionEngine
- [x] `detect()`: run decoder on the post-inference tensor; set `metadata["decode"]="decoded"` and `model_version`; empty list stays success after filtering.
- [x] `get_supported_classes()`: return the 80 COCO labels once the model is loaded.
- [x] Confirm `confidence_threshold` and `nms_threshold` flow from `ComputeSettings` into the engine (already threaded in `CompositionRoot._resolve_detection_engine`) — no new config vars, no duplication.
- [x] Verify headless engine, fallback wiring, `EngineRegistry`, `DetectionStep`, and the analyze pipeline are untouched (composition wiring tests stay green).

### Decoder unit matrix (`tests/unit/test_yolox_decoder.py`)
- [x] 1. Raw tensor decodes to a `DetectedObject` list with valid field types.
- [x] 2. Confidence equals objectness × class score.
- [x] 3. Confidence threshold filters candidates.
- [x] 4. Class filter is honored.
- [x] 5. `max_detections` is honored.
- [x] 6. `bounding_box` values are `[x, y, width, height]` (xywh).
- [x] 7. Coordinates map to the original frame (letterbox inverse exactness on a known synthetic box).
- [x] 8. Out-of-image values are clamped.
- [x] 9. NaN/Inf candidates are dropped, never propagated.
- [x] 10. Class-aware NMS removes same-class duplicates.
- [x] 11. Class-aware NMS keeps overlapping detections of different classes.
- [x] 12. NMS uses the configurable IoU threshold.
- [x] 13. Decoder is deterministic (same input → same output).
- [x] 14. All-filtered output returns an empty list with success.
- [x] 15. Wrong tensor layout raises the typed detection processing error.
- [x] 16. Classes stay technology-neutral (no business/product mapping).

### Engine and integration tests
- [x] Update `tests/unit/test_yolox_onnx_engine.py`: fake-port raw tensor → detected objects; assert `metadata["decode"]=="decoded"`; drop/adjust any "pending" assertions.
- [x] Update `tests/integration/test_onnx_model_runtime.py`: real model → real inference → decoder → structural validity (finite, in-frame, class ids valid); no precision claims; a synthetic image may legitimately produce zero detections.

### Validation
- [x] Run the full suite with the prod venv: `python -m pytest -m "unit or integration"` (services/vision-ai, prod .venv with onnxruntime 1.30.0) — all green; 1 CUDA skip unchanged; never corrupt benchmark historical metrics.
- [x] Run `openspec validate --changes --strict`.
- [x] Review `git status` / `git diff`; no commit, no push, no branch.
- [x] Produce the final 17-point report: real output format, decode approach, decoder location, contracts used/untouched, files changed, config reuse, exception reuse, NMS decision rationale, confidence formula, coordinate mapping, class neutrality, test coverage, integration result, performance/benchmarks untouched, headless fallback intact, validation results, and any contract issues documented (none expected).