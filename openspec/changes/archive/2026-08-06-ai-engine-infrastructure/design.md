## Context

The vision-ai service (FastAPI) already follows hexagonal architecture: `app/core/` holds the domain kernel (`DomainEvent`, `Repository`, `UnitOfWork` protocols), `shared/ports.py` holds cross-cutting port protocols (`StoragePort`, `CachePort`, `MessageBrokerPort`), and 11 engines under `app/engines/` each expose `I<Name>Engine` ABCs with DTOs, events, and exceptions. The `app/pipelines/` directory is currently an empty placeholder. There is no shared runtime today: no DI container, no engine resolution, no event/command messaging, no pipeline orchestration. See proposal.md - Why.

## Goals / Non-Goals

**Goals:**
- A dependency-free, protocol-driven runtime under `services/vision-ai/app/runtime/` (DI container, engine registry, event bus, command bus, lifecycle coordinator).
- A pipeline runtime under `services/vision-ai/app/pipelines/` (builder, context, registry, manager) driven by a `PipelineStep` protocol.
- Interface-only integration ports in `shared/` for future backends, following the existing `Protocol` + `@runtime_checkable` style.
- All modules depend on abstractions; engines depend on the runtime, never the reverse.

**Non-Goals:**
- No engine implementations, algorithms, or processing logic.
- No adapters for OpenCV/ONNX/PyTorch/TensorRT/CUDA/CPU/Storage/Logging/Telemetry/Metrics/Health — only their ports.
- No external DI/bus/telemetry libraries added to `requirements.txt`.
- No changes to existing engine contracts or `app/main.py`.

## Decisions

### 1. Protocol-based interfaces everywhere
Use `typing.Protocol` with `@runtime_checkable` for all new infrastructure interfaces (ports, steps, buses) — matching `shared/ports.py` and `app/core/interfaces.py`. Existing engines keep their `ABC` `I<Name>Engine` base; the runtime is engine-agnostic and only references the shared `IEngine` contract.
*Alternative:* new `ABC` base classes — rejected: protocols enable structural typing, zero coupling, and runtime mocks (`MockFactory`) without inheritance.

### 2. Lightweight in-house DI container
`Container.register(abstraction, factory)` stores bindings; `Container.resolve(abstraction)` lazily invokes the factory with the container itself so factories can resolve their own dependencies (constructor injection). All bindings are singletons by default.
*Alternative:* the `dependency-injector` library — rejected: adds a runtime dependency for a small, stable need, and the user wants the runtime dependency-free.
*Alternative:* FastAPI's `Depends` — rejected: it solves request-scope wiring in the API layer, not service-scope engine/infrastructure wiring.

### 3. Engine registry supports type + identifier resolution
`EngineRegistry.register(engine_type, engine_id, engine)`; `resolve(engine_type)` returns the primary (first-registered) instance, `resolve_by_id(engine_id)` returns any instance. Type registry is validated against known engine types derived from the shared `IEngine` contract set (e.g. `detection`, `tracking`, `inference`).
*Alternative:* single default engine per type — rejected: multiple instances (per-model or per-device) are a realistic future need.

### 4. In-process async buses, later bridgeable to real brokers
`EventBus.subscribe(event_type, handler)` returns an unsubscribe handle; `publish(event)` dispatches to all handlers for the type, awaiting each in a try/except so a failing handler never blocks others. `CommandBus.register(command_type, handler)` and `dispatch(command)` route to a single handler, propagating failure to the dispatcher.
*Alternative:* route everything through `MessageBrokerPort` (Redis) now — rejected: that is an integration to implement, out of scope. The in-process buses are behind the same interfaces a future broker adapter would satisfy.

### 5. Pipeline runtime: builder → registry → manager, one context per run
`PipelineBuilder` builds an ordered `PipelineDefinition` (rejects empty/invalid). `PipelineRegistry` stores definitions by name (rejects duplicates/unknowns). `PipelineManager.execute(name)` runs steps sequentially against a fresh `PipelineContext` (correlation id, key/value shared state, cancellation), aborting on the first step failure; `stop(name)` cancels the active run. Steps satisfy a `PipelineStep` protocol (`name` + `async run(ctx)`), so engines plug in as steps without the manager knowing them.
*Alternative:* graph/DAG pipelines with parallel branches — rejected for now; sequential execution covers the current engine chains and can be layered later without breaking the step contract.

### 6. Integration ports: one port per concern, not per library
Add to `shared/` (extending `shared/ports.py`): `ComputeRuntimePort` (device type, available device, supported precision, load/infer/release — covering ONNX Runtime, PyTorch, TensorRT, CUDA, CPU Runtime behind one interface), `VisionPort` (frame read/convert/resize/draw — OpenCV), `LoggingPort`, `TelemetryPort`, `MetricsPort`, `HealthCheckPort`. `StoragePort` and `MessageBrokerPort` already exist and are reused.
*Alternative:* a separate port per library (e.g. `OnnxPort`, `TorchPort`) — rejected: it couples consumers to a vendor choice and violates the intent of decoupling; a single runtime port with capability reporting keeps consumers backend-agnostic.

## Risks / Trade-offs

- **In-process buses do not span processes or machines** → Adapters implementing the same bus interfaces against `MessageBrokerPort` (Redis) can replace them later with no consumer changes.
- **Custom DI container is minimal (no scopes/lifecycle hooks beyond singletons)** → Sufficient for the current wiring; it can be swapped for a library behind the same `Container` interface without touching consumers.
- **Sequential pipeline execution underutilizes parallel-capable engines** → The `PipelineStep` protocol allows future DAG/parallel orchestration inside the manager without changing step contracts.
- **Engine lifecycle partial failures leave the runtime in a mixed state** → The lifecycle coordinator aggregates per-engine failures (per spec) and stops engines in reverse start order to bound resource leaks.
- **Too many ports could become anemic or drifting contracts** → Ports are kept minimal per concern and consumed only by infrastructure; adapters are the only place that maps them to a concrete backend.

## Migration Plan

- Additive only: new modules under `app/runtime/`, `app/pipelines/`, and new protocols in `shared/`. No existing file behavior changes.
- `app/engines/__init__.py` and existing engine contracts remain untouched.
- Rollback: remove the new modules and added protocols; nothing depends on them yet.
