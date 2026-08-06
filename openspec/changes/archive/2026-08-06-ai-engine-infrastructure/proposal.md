## Why

The vision-ai service defines contracts for 11 AI engines (detection, tracking, inference, classification, etc.), but there is no shared runtime that connects them. Each engine would otherwise need its own wiring for lifecycle, configuration, and communication, making the service tightly coupled and hard to extend with new backends. This change establishes the decoupled infrastructure layer that connects all AI engines: pipeline orchestration, engine resolution, dependency injection, and messaging — plus interface contracts for future integrations. It deliberately contains no processing, no AI, and no algorithms.

## What Changes

- Add a pipeline runtime: `PipelineBuilder` for declarative composition, `PipelineContext` for shared state and cancellation, `PipelineRegistry` for registration, and `PipelineManager` for lifecycle and execution orchestration.
- Add an `EngineRegistry` to register and resolve engine instances by type, and a dependency injection container so engines and infrastructure resolve dependencies through abstraction.
- Add an in-process `EventBus` for pub/sub domain events and a `CommandBus` for command dispatch, enabling engines to communicate without direct references.
- Add interface-only integration ports (protocols) for future backends: OpenCV, ONNX Runtime, PyTorch, TensorRT, CUDA, CPU Runtime, Storage, Logging, Telemetry, Metrics, and Health Check. No integration is implemented.
- Keep all existing engine contracts unchanged. Nothing here depends on a specific engine implementation.

## Capabilities

### New Capabilities
- `pipeline-infrastructure`: Building, registering, executing, and managing pipelines that orchestrate AI engine execution.
- `engine-registry`: Central engine registry and dependency injection container for registering and resolving engines and services by abstraction.
- `event-command-bus`: In-process event bus (pub/sub) and command bus for decoupled communication between engines and infrastructure.
- `integration-ports`: Interface contracts for future integrations (OpenCV, ONNX Runtime, PyTorch, TensorRT, CUDA, CPU Runtime, Storage, Logging, Telemetry, Metrics, Health Check), decoupled from implementation.

### Modified Capabilities
- None. Existing engine specs (inference-engine, detection-engine, etc.) are not changed.

## Impact

- Code: new runtime modules under `services/vision-ai/app/` (e.g. `runtime/` for DI, registries, buses; `pipelines/` for pipeline runtime; interface-only `integrations/` ports) and `services/vision-ai/shared/` where cross-cutting ports belong.
- APIs: no public HTTP/API contract changes; existing engine interfaces and DTOs remain untouched.
- Dependencies: no new runtime dependencies are implemented in this change (integration libraries such as OpenCV/ONNX/PyTorch/TensorRT/CUDA are referenced only through future-agnostic protocol contracts).
- Systems: enables future engine wiring, telemetry, and health reporting without modifying engine implementations.
