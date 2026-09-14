## 1. Configuración del runtime

- [x] 1.1 Add `ComputeSettings` group (`VISION_COMPUTE_` prefix) in `config/settings.py`: `runtime` (headless|onnx, default headless), `model_name`, `model_path`, `input_size` (default [416,416]), `execution_providers` (default ["CPUExecutionProvider"]), `confidence_threshold` (0.5), `nms_threshold` (0.4); with pydantic validators (provider list non-empty, input_size positive symmetric, threshold ranges, no absolute Windows paths).
- [x] 1.2 Mount `compute: ComputeSettings` in `VisionAISettings` and add unit tests for the new settings group (defaults, env overrides, invalid `runtime` value rejected).

## 2. Adapter ONNX Runtime (ComputeRuntimePort)

- [x] 2.1 Implement `OnnxRuntimeComputeRuntimeAdapter` in `app/adapters/compute/onnx_runtime_adapter.py` implementing `shared.ports.ComputeRuntimePort` (module-level `onnxruntime` import guarded so importing the module never crashes without the package).
- [x] 2.2 Implement `load_model`: validate path exists + `.onnx` extension; create a single `ort.InferenceSession(path, providers=validated_providers, sess_options=...)`; verify input/output shapes against expected YOLOX shapes (1x3x416x416 -> 1x3549x85); return a model handle.
- [x] 2.3 Implement `infer`: reuse the cached session (never recreate per call), accept a float32 NCHW tensor via `params`/input_data, return the raw output; release resources in `release_model`.
- [x] 2.4 Implement capability reporting: `device_type`, `available_device`, `supported_precision` derived only from the providers actually available/used (never claim GPU when absent).
- [x] 2.5 Raise typed errors (missing file, wrong extension, shape mismatch, provider unavailable, invalid handle, inference failure) instead of leaking raw ORT exceptions.
- [x] 2.6 Add typed error types for the adapter with `ComputeRuntimePort`-compatible semantics (can be a small local exception hierarchy in the adapter module).

## 3. Detección real con YOLOX-Nano (IDetectionEngine)

- [x] 3.1 Add optional `frame_data: Optional[bytes]` field to `DetectionInput` in `app/engines/detection/contracts/dto/detection_dto.py` (additive, frozen DTO).
- [x] 3.2 Implement `YOLOXOnnxDetectionEngine` in `app/engines/detection/onnx/yolox_onnx_engine.py` implementing `IDetectionEngine` and delegating session work to the ONNX runtime adapter.
- [x] 3.3 Implement numpy-only preprocessing: raw frame bytes of `frame_reference.width/height` -> float32 NCHW tensor of `input_size` (letterbox resize + `/255`), with unit-testable pure function.
- [x] 3.4 Implement `detect`: require `frame_data` (raise `DetectionInputException` if absent), run real inference through the adapter, map to `DetectionOutput` with `model_version` reflecting the real model and `metadata["decode"]="pending"` while the decoder is pending.
- [x] 3.5 Implement `detect_batch`, `get_supported_classes` (configured label list; empty while decode pending), and threshold handling (`DetectionInput.confidence_threshold` wins over configured default; invalid range raises `DetectionInputException`).
- [x] 3.6 Map adapter/load failures to the existing detection exception hierarchy (`DetectionModelNotFoundException`, `DetectionProcessingException`).
- [x] 3.7 Document the pending YOLOX decoder contract (1x3549x85 raw -> `DetectedObject`) in the engine module docstring referencing the spec; do NOT implement an improvised decoder and do NOT claim validated precision.

## 4. Cableado en CompositionRoot

- [x] 4.1 In `app/runtime/composition.py::_register_engines`, when `compute.runtime == "onnx"` eagerly initialize the real engine (load the session) and, on success, `register_engine("detection", "yolox-onnx-detector-1", engine, IDetectionEngine)` (last-wins container binding picks it up in `_register_analyze_pipeline`).
- [x] 4.2 On real-engine load failure (missing model, invalid provider, onnxruntime unavailable) fall back to registering headless binding with a clear warning; never raise out of wiring.
- [x] 4.3 Ensure `EngineRegistry` reflects the single active detection engine and `LifecycleCoordinator` start remains idempotent for the real engine.
- [x] 4.4 Confirm `Registration` order keeps the headless engine available as default when `runtime` is `headless`; add a composition wiring unit test covering onnx (real loaded) and fallback (load failure) paths without requiring onnxruntime at import time.

## 5. Dependencia onnxruntime (confirmada explícitamente)

- [x] 5.1 STOP-and-ask: present the single required production dependency change `onnxruntime>=1.19` (with rationale from design D7) and obtain explicit user confirmation before editing `requirements.txt`.
- [x] 5.2 Only after confirmation, append `onnxruntime>=1.19` to `services/vision-ai/requirements.txt` and verify the file diff (no other dependency changes).

## 6. Tests

- [x] 6.1 Unit tests for `OnnxRuntimeComputeRuntimeAdapter` error paths that do NOT import onnxruntime (path/extension/provider/shape validation via injected or skipped module).
- [x] 6.2 Integration/model-runtime tests (`pytest.importorskip("onnxruntime")`, read-only use of `benchmarks/models/yolox_nano.onnx`, no downloads, no internet): session loads, output shape 1x3549x85 finite, session reuse, provider validation, CPU default, no GPU claim.
- [x] 6.3 Unit tests for `YOLOXOnnxDetectionEngine` against an in-process fake `ComputeRuntimePort` (existing pattern in `tests/adapters/compute_runtime.py`): preprocessing numeric checks, empty-decode-pending output metadata, threshold handling, missing-frame_data error, batch.
- [x] 6.4 Regression: run full production suite (`.venv`) and confirm all existing tests still pass with headless default; add/adjust composition and `/analyze` integration tests only as needed.

## 7. Validación y entrega

- [x] 7.1 Run `python -m pytest` in `services/vision-ai` (unit+integration) and confirm the default suite passes with `onnxruntime` absent (falls back/skips cleanly).
- [x] 7.2 Run `openspec validate --changes --strict` and fix any validation issues.
- [x] 7.3 Run `git status` / `git diff` to confirm only intended files changed (no benchmark data touched, no model files changed, no commits).
- [x] 7.4 Deliver the final report covering: architecture found, design decisions, created/modified files, contracts, adapter behavior, configuration, integrations, test results, `openspec` validation, git status, limitations (decoder pending, precision unvalidated), pending items (DINOv2/Android), and how to swap the active model/runtime.