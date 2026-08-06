# Angel Vision AI Service

Vision analysis microservice built on a hexagonal, protocol-driven architecture.
The service is structured so that AI engines, pipelines, and infrastructure
components are connected through abstractions (ports) instead of concrete
implementations, keeping the domain core isolated from any backend (Redis,
MinIO, ONNX Runtime, OpenCV, ...).

This README covers the general architecture, module responsibilities, engine
relationships, the pipeline flow, testing, best practices, and future extension
points. See [ARCHITECTURE.md](./ARCHITECTURE.md) for the full layout and
[docs/ARCHITECTURE_AUDIT.md](./docs/ARCHITECTURE_AUDIT.md) for the architectural
audit.

## Architecture Overview

Dependencies flow **inward only**: outer layers may depend on inner layers,
inner layers never import from outer layers.

```
config/          Settings abstraction (VisionAISettings, grouped env-prefixed config)
shared/          Shared Kernel: DTOs, Result monad, exceptions, integration ports
app/core/        Domain Kernel: entities, value objects, domain events, repository protocols
app/runtime/     Engine infrastructure: DI container, engine registry, event/command buses, lifecycle
app/pipelines/   Pipeline orchestration: step protocol, context, builder, registry, manager
app/engines/     Engine contract packages (detection, tracking, inference, ...)
app/api/         Inbound HTTP adapters: routers, schemas, middleware (scaffold)
app/main.py      Application entry point
tests/           Test infrastructure (pyramid, fixtures, adapters)
```

## Module Responsibilities

### `shared/` — Shared Kernel

Cross-cutting contracts used by every layer, free of framework dependencies:

- `ports.py` — the integration ports: `StoragePort`, `MessageBrokerPort`,
  `CachePort`, `ComputeRuntimePort`, `VisionPort`, `LoggingPort`,
  `TelemetryPort`, `MetricsPort`, `HealthCheckPort`, `SpanHandle`. They are
  interface-only protocols; no backend library is imported here.
- `exceptions.py` — the `VisionAIError` hierarchy (`NotFoundError`,
  `ValidationError`, `ConflictError`, `ExternalServiceError`) with structured
  `error_code` / `details`.
- `result.py` — `Result[T, E]` monad for expected failures.
- `dto.py` — `RequestDTO` / `ResponseDTO` / `ErrorDTO`.

### `config/` — Configuration

`VisionAISettings` aggregates grouped settings (`AppSettings`, `RedisSettings`,
`MinIOSettings`, `PipelineSettings`), each namespaced with its own environment
prefix (`VISION_APP_`, `VISION_REDIS_`, `VISION_MINIO_`, `VISION_PIPELINE_`).

### `app/core/` — Domain Kernel

Entities, value objects, aggregates, domain events, and the `Repository[T]` /
`UnitOfWork` protocols. This is the innermost ring: it depends on nothing.

### `app/runtime/` — Engine Infrastructure Runtime

The glue that connects engines without coupling them to each other or to
concrete backends:

- `container.py` — dependency injection container. Bindings map an abstraction
  to a factory; resolution is lazy and singleton-cached. Factories receive the
  container so they can resolve their own dependencies.
- `engine_registry.py` — registers engines by engine type + unique id and
  resolves the primary instance per type or by id. Engine types are validated
  against the known engine contract set.
- `event_bus.py` — async pub/sub keyed by event type. Handler failures are
  isolated (one failing handler never blocks the others). Every publish is
  recorded as a `MessageRecord` for observability.
- `command_bus.py` — async command dispatch with a single handler per command
  type, typed `CommandNotFoundError`, and dispatch records.
- `lifecycle.py` — `LifecycleCoordinator` runs `initialize` / `start` / `stop`
  across every registered engine, aggregating per-engine failures and stopping
  in reverse start order.
- `exceptions.py` — typed infrastructure errors deriving from
  `InfrastructureError`.

### `app/pipelines/` — Pipeline Orchestration

Declarative composition of engine steps into ordered pipelines:

- `context.py` — `PipelineStep` protocol (`name` + `async run(ctx)`) and
  `PipelineContext` (correlation id, shared key/value state, cancellation).
- `builder.py` — `PipelineBuilder` produces a validated, ordered
  `PipelineDefinition`; empty or invalid pipelines are rejected.
- `registry.py` — named pipeline registration/resolution with typed errors.
- `manager.py` — `PipelineManager` executes a pipeline on a fresh context per
  run, aborts on the first failing step, supports cooperative `stop()`
  cancellation, and reports idle/running status.

### `app/engines/` — Engine Contracts

Contract packages for each engine type — detection, tracking, spatial memory,
classification, counting, inference, comparison, assistant, learning, training,
quality. Each package lays out `contracts/` (interfaces, events, DTOs,
exceptions), `entities/`, `services/`, `repositories/`, and `controllers/`.
The engine registry's `KNOWN_ENGINE_TYPES` mirrors this set.

> Note: `app.engines` is currently **not importable** (broken relative imports
> and unresolved symbols). This is a known, approval-gated defect — see
> `docs/ARCHITECTURE_AUDIT.md`.

### `app/api/`, `app/application/`, `app/main.py`

Inbound HTTP layer (routers, schemas, middleware) and application services.
Currently these are protocol scaffolds: the `/analyze` endpoint is a stub and
the runtime/pipelines are not yet wired into `app/main.py`. This is documented
as approval-gated work — see the audit.

## Engine Relationships

Engines never call each other directly. They communicate through the runtime:

- **Lifecycle** — the `LifecycleCoordinator` drives every registered engine
  through `initialize` / `start` / `stop`, so engines stay lifecycle-compatible
  without knowing about each other.
- **Events** — engines (or use cases) publish domain events on the `EventBus`;
  interested engines subscribe by event type. A publisher never knows who
  receives its event.
- **Commands** — a use case dispatches a command on the `CommandBus` and a
  single registered handler performs the operation; the dispatcher never knows
  the concrete handler.
- **Engines as pipeline steps** — an engine can be exposed as a `PipelineStep`
  and composed into an ordered pipeline, executing against a shared
  `PipelineContext`.
- **Ports** — whenever an engine needs a backend (storage, broker, compute
  runtime, logging, telemetry, metrics), it depends on the port protocol, and
  an adapter (infrastructure) provides the concrete implementation.

## Pipeline Flow

A pipeline run through the runtime looks like this:

1. A use case (or event handler) calls `PipelineManager.execute(name)`.
2. The manager resolves the `PipelineDefinition` from the `PipelineRegistry`
   (`PipelineNotFoundError` if absent).
3. A fresh `PipelineContext` is created with a new correlation id, so no state
   leaks between runs.
4. Steps run **in order** against the shared context. Each step may read/write
   context state (`ctx.get` / `ctx.set`), access adapters through ports, and
   publish domain events.
5. On the first step failure the run aborts with a typed `PipelineRunError`
   carrying the failing step name and the underlying cause.
6. On completion the manager returns a `PipelineRunResult` with the ordered
   step results and total duration in milliseconds.
7. `PipelineManager.stop(name)` requests cooperative cancellation; steps can
   `await ctx.wait_for_cancellation()` to observe it.

```
PipelineBuilder ──build──▶ PipelineDefinition ──register──▶ PipelineRegistry
                                                                │ resolve
                                                                ▼
use case ──execute──▶ PipelineManager ──▶ PipelineContext ◀──▶ PipelineStep.run(ctx)
                                              │
                                              └──▶ adapters via ports (storage, logging, ...)
```

## Testing

The service uses a marker-driven test pyramid configured in `pytest.ini`.
Run the default fast verification set (unit + integration) with:

```bash
python -m pytest
```

Categories are selected independently:

```bash
python -m pytest -m unit          # fast, isolated component tests
python -m pytest -m integration   # real in-process components + in-process adapters
python -m pytest -m performance   # latency/throughput vs env-configurable thresholds
python -m pytest -m benchmark     # pytest-benchmark snapshots (no assertions)
python -m pytest -m stress        # asyncio concurrent-load stability
```

Notes:

- Expensive categories (`performance`, `benchmark`, `stress`) are excluded
  from the default run.
- No external services are required: integration tests use the in-process
  adapters in `tests/adapters/`, which implement the real port protocols with
  isolated per-instance state (`AdapterFactory` builds fresh instances).
- Shared fixtures (fresh per test) live in `tests/conftest.py`:
  `test_settings`, `container`, `engine_registry`, `event_bus`, `command_bus`,
  `pipeline_registry`, `pipeline_manager`.
- Performance thresholds are environment-configurable with lenient defaults
  (`TEST_PERF_MAX_EVENT_LATENCY_MS`, `TEST_PERF_MIN_EVENT_OPS_PER_SEC`, ...).
- Stress load is environment-configurable (`TEST_STRESS_TASKS`,
  `TEST_STRESS_DURATION_SECONDS`, `TEST_STRESS_FAILURE_RATE`, ...).
- Coverage is opt-in so adoption stays frictionless. To gate on coverage:

  ```bash
  python -m pytest -m "unit or integration" --cov=app --cov=shared --cov=config --cov-fail-under=80
  ```

Every test must carry a category marker (via `pytestmark = pytest.mark.<category>`).

## Best Practices

- **Depend on abstractions.** Code should depend on port protocols
  (`shared/ports.py`), never on a concrete backend library.
- **Keep the domain pure.** `app/core/` must not import from `shared/`,
  `config/`, or any outer layer.
- **Engines communicate via events/commands**, never by importing each other.
- **Prefer `Result[T, E]` for expected failures** and typed exceptions for
  unexpected ones.
- **Write tests at the right level.** Unit tests isolate one component;
  integration tests compose real components with in-process adapters; use
  performance/benchmark/stress selectively, not in the default run.
- **Add a category marker to every test** so it participates in the pyramid.

## Extension Points

- **New engine** — add a contract package under `app/engines/<type>/` matching
  the `KNOWN_ENGINE_TYPES` convention, implement `initialize/start/stop`, and
  register it in the `EngineRegistry`.
- **New pipeline** — compose existing engine steps with `PipelineBuilder` and
  register the definition in the `PipelineRegistry`.
- **New backend** — implement one of the port protocols in `shared/ports.py`
  as an adapter and bind it in the `Container`; no engine code changes.
- **Wiring the runtime into the app** (approval-gated) — provide a
  `DependencyProvider` and use-case implementations in `app/application/`,
  connect `app/runtime/` and `app/pipelines/` in `app/main.py`, and replace the
  `/analyze` stub.
- **Repairing the engine contracts** (approval-gated) — fix the relative
  imports and unresolved `IRepository`/`IController` references so
  `app.engines` becomes importable and testable.
