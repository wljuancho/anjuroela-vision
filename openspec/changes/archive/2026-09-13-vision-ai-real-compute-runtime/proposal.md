## Why

The service currently runs only `HeadlessDetectionEngine`, which returns zero detections. The port contract `ComputeRuntimePort` exists and `_RuntimeInferenceAdapter` delegates to it, but no concrete runtime adapter is implemented, so the detection contract can never produce real results. The benchmark proved YOLOX-Nano (ONNX, 3.49 MB, 1x3x416x416 -> 1x3549x85) is viable in-process on CPU (p50 ~53.9 ms), so the first real runtime adapter should be introduced now without coupling application/domain layers to the model.

## What Changes

- **Add** `OnnxRuntimeComputeRuntimeAdapter` implementing the existing `ComputeRuntimePort` contract (`shared/ports.py`) using ONNX Runtime, with session reuse, provider selection/validation, device/precision capability reporting, model load/release, and typed errors.
- **Add** `YOLOXOnnxDetectionEngine` implementing the existing `IDetectionEngine` contract, wired in the CompositionRoot behind the existing contract so `DetectionStep` and the `/analyze` pipeline consume it unchanged.
- **Add** optional pixel payload to `DetectionInput` (additive, non-breaking) so a real engine can receive frame data through the existing DTO — the current contract only carries a `FrameReference`, which is not enough for actual inference.
- **Add** a compute/detection settings group (`VISION_COMPUTE_`) selecting the active runtime (`headless` default, `onnx`), model path, execution providers (default `CPUExecutionProvider`), input size, and confidence threshold. GPU is never assumed or claimed; `available_device` must reflect the actually available providers.
- **Keep** `HeadlessDetectionEngine`, `EngineRegistry`, `CompositionRoot`, `DetectionStep` and all business rules unchanged. The headless engine stays as the default and as a fallback if the real engine cannot load.
- **Document** the YOLOX decoder/postprocess (1x3549x85 raw -> contract `DetectedObject`) as **PENDING**: it does not exist in the project and will not be improvised in this change. Precision will not be claimed as validated.
- **Add** `onnxruntime>=1.19` to `requirements.txt` (strictly necessary for the adapter). This is the only production dependency change; it will be flagged and confirmed before applying (`torch`, `ultralytics`, `paddleocr`, `pyzbar`, etc. are NOT added).
- No model downloads; the existing `services/vision-ai/benchmarks/models/yolox_nano.onnx` is used read-only in integration/model-runtime tests only.

## Capabilities

### New Capabilities
- `onnx-compute-runtime`: behavior of a real ONNX Runtime adapter behind the existing `ComputeRuntimePort` (load, validate, infer, release, session reuse, provider/device reporting, typed errors).
- `yolox-detection-engine`: real YOLOX-Nano detector behind the existing `IDetectionEngine` (preprocessing, real inference through the compute port, contract mapping, documented pending decoder, provider/threshold handling, headless fallback).

### Modified Capabilities
- `detection-engine`: the existing `DetectionInput` DTO requirement is extended to allow an optional raw frame payload (currently it only carries a `FrameReference`), which real detection requires.

## Impact

- **Code (new)**: `app/adapters/compute/onnx_runtime_adapter.py` (ComputeRuntimePort impl), `app/engines/detection/onnx/yolox_onnx_engine.py` (IDetectionEngine impl), tests under `tests/unit/`, `tests/integration/`, and model-runtime path.
- **Code (modified)**: `config/settings.py` (+`ComputeSettings` group), `app/runtime/composition.py` (wire real engine behind the contract, keep headless), `app/engines/detection/contracts/dto/detection_dto.py` (+optional `frame_data`), `requirements.txt` (+`onnxruntime>=1.19`, after confirmation).
- **Unchanged**: `IDetectionEngine`, `DetectionOutput`, `DetectedObject`, `EngineRegistry`, `DetectionStep`, pipelines, business rules, `/analyze` response format, headless engine.
- **Dependencies**: `onnxruntime>=1.19` added to production requirements (already available in `benchmarks/requirements-benchmark.txt`). No new heavy frameworks.
- **Model**: `benchmarks/models/yolox_nano.onnx` (Apache-2.0) referenced read-only; never downloaded by tests or runtime.