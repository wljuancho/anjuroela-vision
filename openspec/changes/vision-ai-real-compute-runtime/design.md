## Context

See `proposal.md` for the motivation. Current state (verified during exploration):

- The service runs only `HeadlessDetectionEngine` (zero detections). It is registered in `CompositionRoot._register_engines` (`app/runtime/composition.py:73-79`) and injected into `DetectionStep` via `container.resolve(IDetectionEngine)` at `composition.py:100`. `Container.register` is **last-wins** (`container.py:37`), so the active engine can be swapped by re-registering the binding.
- The port `ComputeRuntimePort` (`shared/ports.py:108-147`) already defines `load_model` / `infer` / `release_model` + `device_type` / `available_device` / `supported_precision`. `_RuntimeInferenceAdapter` (`app/adapters/inference.py:24`) already consumes this port for the `IInferenceEngine` contract, but no concrete runtime implementation exists in `app/`.
- `DetectionInput.frame` holds a `FrameReference` (id/source/dims) with **no pixel data** (`detection_dto.py:25`; `FrameReference` in `shared/dto.py:94`). Real inference requires pixels, so the input DTO needs an additive optional payload.
- The YOLOX-Nano model is on disk read-only at `services/vision-ai/benchmarks/models/yolox_nano.onnx` (in 1x3x416x416, out 1x3549x85, no decode/NMS in graph — see `benchmarks/scripts/validate_models.py:38-41`). `onnxruntime>=1.19` exists only in the benchmark venv, not in the production `requirements.txt`.
- Exception hierarchy for the detection domain is typed and complete (`detection_exceptions.py`): `DetectionModelNotFoundException`, `DetectionInputException`, `DetectionProcessingException`, `DetectionGPUException`.
- Production dependencies are heavy (torch, ultralytics, paddleocr, pyzbar) but **none is imported** anywhere in `app/`; adding `onnxruntime` is the only required new dependency.

## Goals / Non-Goals

**Goals:**
- Provide a real, reusable ONNX Runtime adapter behind the existing `ComputeRuntimePort`.
- Provide a real `YOLOXOnnxDetectionEngine` behind the existing `IDetectionEngine`, activated by configuration, with the `analyze` pipeline, `DetectionStep`, `EngineRegistry` and business rules unchanged.
- Keep headless as default and fallback; never crash or change the analyze contract when the real engine cannot start.
- Make everything verifiable: no improvised YOLOX decoder, precision never claimed as validated.

**Non-Goals:**
- Implementing the YOLOX decode/NMS postprocessor (documented as pending, see below).
- Wiring the `IInferenceEngine` path (`ServerInferenceAdapter`) to the new adapter.
- Claiming or producing validated detection accuracy, or other backends (PyTorch/TensorRT).
- Downloading or copying the model; deploying a model location strategy for production.
- Modifying the `detection-engine` contract beyond the additive `frame_data` field.

## Decisions

### D1. Adapter implements the existing `ComputeRuntimePort`, not a new port
`OnnxRuntimeComputeRuntimeAdapter` implements `ComputeRuntimePort` exactly: `device_type` / `available_device` / `supported_precision`, `load_model(model_id, model_path, options)` returning a handle, `infer(handle, input_data, params)` returning the raw result, and `release_model(handle)`.

- Constructor takes: requested execution providers (validated against `onnxruntime.get_available_providers()`), optional session options.
- `load_model`: validate path exists + is `.onnx`; create one `ort.InferenceSession(path, providers=providers, sess_options=...)`; verify input/output shapes against `options["expected_input_shapes"]` / `options["expected_output_shapes"]` (defaults YOLOX: 1x3x416x416 → 1x3549x85); return handle. Failures raise typed adapter errors.
- `infer`: run the cached session (`session.run(None, {input_name: tensor})`), never recreating it; return the raw output list. `input_data` is a numpy `float32` tensor NCHW.
- `release_model`: drop the session.
- Capability reporting derives from the providers **actually used**; `available_device` never reports GPU unless a GPU provider is truly present.
- **Rationale**: reuses an existing documented port (no contract invention), matches the `integration-ports` spec, and stays reusable by `_RuntimeInferenceAdapter`.
- **Alternatives rejected**: (a) new bespoke runtime interface — contradicts "no new contract if one fits"; (b) implementing the runtime directly inside the engine — loses reusability and mixes concerns.

### D2. Real detection engine behind `IDetectionEngine`, consuming the port
`YOLOXOnnxDetectionEngine(IDetectionEngine)` in `app/engines/detection/onnx/`, owning pre/post-processing while delegating session work to `OnnxRuntimeComputeRuntimeAdapter`:

- `initialize(config)`: build the adapter from settings, `load_model("yolox-nano", model_path, options=...)` (load path relative to config; no absolute Windows paths), store handle. Load failures raise `DetectionModelNotFoundException` (never-on-load mapping) or `DetectionProcessingException`.
- `detect(detection_input)`: require `detection_input.frame_data` (raw bytes) — absent bytes raise `DetectionInputException`; preprocess to 1x3xinput_size float32 NCHW (numpy-only letterbox + `/255`); `await adapter.infer(handle, tensor)`; then map to `DetectionOutput`. While the decoder is pending: return empty `detected_objects`, `model_version` reflecting the real model, and `metadata={"decode": "pending", ...}`; `processing_time_ms` reflects real inference.
- Threshold: `detection_input.confidence_threshold` wins when provided, else configured default; invalid ranges raise `DetectionInputException`.
- `get_supported_classes`: returns the configured label list (empty while the decode mapping is pending).
- **Rationale**: the engine, not the port, owns model-specific pre/post-processing; adapter stays generic (matches `onnx-compute-runtime` spec "raw output responsibility").
- **Alternatives rejected**: engine acting as the ComputeRuntime adapter (couples detection domain to ORT); routing detection through `IInferenceEngine` (extra indirection with no benefit today).

### D3. Additive optional `frame_data` on `DetectionInput`
`DetectionInput` gains an optional `frame_data: Optional[bytes]` in `detection_dto.py`. The payload is raw pixel bytes of dimensions `frame_reference.width/height` (channels-last). Preprocessing in the engine decodes/resizes with numpy only. `DetectionStep` and headless engine are unaffected (headless builds the same DTO without the field).

- **Rationale**: additive + non-breaking (existing constructors/tests continue), the minimal contract change that makes real inference possible, and JSON-serializable for future pipeline transport.
- **Alternatives rejected**: (a) reading pixels from `video_url` in the engine — out of responsibility and would couple engine to media I/O; (b) numpy.ndarray field — breaks frozen-DTO serialization boundaries.

### D4. New `ComputeSettings` config group (`VISION_COMPUTE_`)
Add `ComputeSettings(BaseSettings)` in `config/settings.py`, mounted in `VisionAISettings.compute`:

- `runtime: str = "headless"` (allowed `headless` | `onnx`; invalid values rejected at settings load).
- `model_name: str = "yolox-nano"`, `model_path: str = ""`.
- `input_size: list[int] = [416, 416]` (positive, symmetric enforced by validator).
- `execution_providers: list[str] = ["CPUExecutionProvider"]` (default CPU; validated against availability at load time, not silently ignored).
- `confidence_threshold: float = 0.5` (validated 0..1), `nms_threshold: float = 0.4` (reserved for the future decoder).

`PipelineSettings.enable_gpu` stays untouched; GPU is expressed through `execution_providers`.

### D5. CompositionRoot wiring with eager load + fallback
In `_register_engines` (`composition.py:73`):

1. Always trust default: if `settings.compute.runtime != "onnx"` → register `headless-detector-1` bound to `IDetectionEngine` (unchanged behavior).
2. If `runtime == "onnx"` → construct `YOLOXOnnxDetectionEngine(settings.compute)` and **eagerly** `initialize()` (loads the session synchronously). On success: `register_engine("detection", "yolox-onnx-detector-1", engine, IDetectionEngine)` — since `Container.register` is last-wins and runs before `_register_analyze_pipeline`, the pipeline picks up the real engine. On failure (missing model, invalid provider, missing onnxruntime): log a clear warning and register headless instead (fallback). Never raise out of wiring.
3. `active_engine` is reflected in `EngineRegistry` (single active detection engine, headless only when it is the fallback).
4. `LifecycleCoordinator` then does its normal `initialize/start` pass over the registry; the real engine's `initialize/start` are idempotent.

- **Rationale**: fail-fast at startup with explicit fallback, no pipeline signature changes, matches `test_runtime_integration.py` and the existing `CompositionRoot` unit test pattern.
- **Alternatives rejected**: lazy load on first `/analyze` (delays a hard error until request time); unregistering headless (would break registry/list expectations).

### D6. Decoder is PENDING and documented, not improvised
No YOLOX decode/NMS exists in the project and none is fabricated. `detect()` runs real inference and returns an empty detection list with `metadata["decode"] = "pending"`, so the pipeline stays functional and honest. A dedicated `yolox_decode` contract is reserved in code documentation and in the spec for a follow-up change (needs its own verified implementation + ground-truth validation before any accuracy claim).

### D7. `requirements.txt`: single additive dependency, gated on confirmation
`onnxruntime>=1.19` is strictly required for the adapter. Per the change constraints it is **not applied silently**: a task stops and asks the user to confirm before editing `requirements.txt`. No other dependency is added; nothing heavy (torch/ultralytics/paddleocr/pyzbar) is installed or imported.

## Risks / Trade-offs

- **onnxruntime not installed in the run/test venv** → the adapter cannot run. Mitigation: unit tests never require onnxruntime (fake port / error paths); model-runtime tests use `pytest.importorskip("onnxruntime")` so the suite passes without it; runtime wiring falls back to headless with a clear log.
- **GPU falsely reported/claimed** → violation of the spec. Mitigation: `available_device`/`supported_precision` derive only from `ort.get_available_providers()` result actually used; never guessed.
- **Silent fallback hides misconfiguration** → running headless when `onnx` was requested could go unnoticed. Mitigation: loud structured warning at wiring with reason (missing file / provider / package).
- **Session reuse thread-safety** → singleton engine shared across requests. Mitigation: `onnxruntime` `InferenceSession.run` is thread-safe; single session per model, reused for all infer calls; no per-call sessions.
- **Decoder pending leaves detection empty** → product-visible limitation. Mitigation: explicit `metadata["decode"]="pending"` + design/spec documentation; accuracy never claimed.
- **Absolute Windows paths in config** → breaks portability. Mitigation: settings validator rejects absolute paths; tests use relative paths inside `services/vision-ai`.

## Migration Plan

1. No DB, API, or storage changes. `/analyze` response format unchanged.
2. Activation is fully config-driven: set `VISION_COMPUTE_RUNTIME=onnx` + `VISION_COMPUTE_MODEL_PATH=<relative path to yolox_nano.onnx>`; install `onnxruntime>=1.19` after explicit confirmation.
3. Rollback: unset `VISION_COMPUTE_RUNTIME` (or use `headless`) → previous headless behavior immediately; no code changes needed.
4. The benchmark model remains untouched; runtime model location strategy for real deployments is explicitly out of scope.

## Open Questions

None that change the specs, approach, or task breakdown.