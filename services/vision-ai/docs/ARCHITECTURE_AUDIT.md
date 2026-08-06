# Vision AI Service — Architecture Audit

Full architectural audit of the `services/vision-ai` service across nine axes:
Clean Architecture, Domain-Driven Design (DDD), SOLID, Dependency Injection (DI),
separation of responsibilities, coupling, scalability, maintainability, and
testability.

Each section states a verdict, lists evidence with file references, and notes
findings. The final section, **Approval-gated improvements**, lists the four
defects that require explicit approval to fix because they modify structure or
logic. This audit is part of the `vision-ai-test-infrastructure` change; the
defects themselves are **not** fixed by it.

Audited at the time of the `ai-engine-infrastructure` archive (runtime and
pipelines present, engines contracted but unwired).

---

## 1. Clean Architecture

**Verdict: Structure is sound; the outer rings are incomplete.**

The service is organized into concentric rings with inward-only dependency
rules (`ARCHITECTURE.md`):

| Ring | Contents |
|------|----------|
| Frameworks / drivers | `app/main.py` (FastAPI entry point) |
| Interface adapters | `app/api/` (routers, schemas, middleware) |
| Use cases | `app/application/` (services, use cases, pipeline) |
| Entities | `app/core/` (entities, value objects, aggregates) |
| Shared kernel | `shared/` (DTOs, Result, exceptions, ports) |
| Configuration | `config/` (settings classes, factory protocol) |

Evidence that the inward direction is respected: `app/runtime/` and
`app/pipelines/` import only `shared/` and `app/core/`; `shared/ports.py`
imports no backend library and `tests/test_ports.py` enforces this.

**Findings:**

- The runtime and pipelines exist but are **not wired** into `app/main.py`
  (no composition root), so the app does not yet use them.
- The use-case layer (`app/application/`) has no concrete implementations.
- `app/api/` is a scaffold: routers/schemas exist but there is no concrete
  wiring, and `/analyze` is a stub.

## 2. Domain-Driven Design (DDD)

**Verdict: Tactical patterns are in place; strategic integration is pending.**

- **Entities / Value Objects / Aggregates**: `app/core/entities.py` defines
  `BaseEntity`, `BaseValueObject`, `AggregateRoot`.
- **Domain Events**: `app/core/interfaces.py` defines the `DomainEvent`
  protocol; `app/runtime/event_bus.py` provides pub/sub delivery with
  observability records (`MessageRecord`).
- **Repositories**: `Repository[T]` protocol exists in `app/core/interfaces.py`;
  engine contract packages declare repository interfaces.
- **Results**: `shared/result.py` provides `Result[T, E]` / `Ok` / `Error` for
  expected failures; `ARCHITECTURE.md` documents the exception-vs-Result policy.

**Findings:**

- No concrete repository or persistence implementation exists; repository
  interfaces are contractual only.
- The domain event flow is only exercised through the in-process bus in tests;
  it is not yet connected to any real use case.
- `app/core/domain/patterns/specifications.py` is **unimportable**, so the
  specification pattern is unavailable to domain code (see gated defects).

## 3. SOLID

**Verdict: Largely satisfied in the runtime; engine contracts break it.**

- **Single Responsibility**: modules have one reason to change — `container.py`
  (DI), `engine_registry.py` (registration/resolution), `event_bus.py`
  (pub/sub), `command_bus.py` (dispatch), `lifecycle.py` (lifecycle phases).
- **Open/Closed**: extension happens through protocols (`PipelineStep`,
  integration ports) rather than modification.
- **Liskov Substitution**: any protocol implementation is interchangeable; the
  in-process adapters in `tests/adapters/` satisfy `runtime_checkable`
  protocol checks.
- **Interface Segregation**: `shared/ports.py` defines small, focused protocols
  (storage, broker, logging, telemetry, metrics, compute, vision, health).
- **Dependency Inversion**: runtime depends on port protocols, not concrete
  backends; `Container` binds abstractions to factories.

**Findings:**

- Engine contract packages reference `IRepository`/`IController` symbols that
  do not exist, which breaks their importability (see gated defects).
- `specifications.py` misuses `@runtime_checkable` on a non-protocol class
  (see gated defects).

## 4. Dependency Injection

**Verdict: The container is clean; it is simply never composed.**

`app/runtime/container.py` implements a dependency-free DI container: bindings
map an abstraction to a factory, resolution is lazy and singleton-cached,
factories receive the container for constructor injection, and cycles are
detected (`CircularDependencyError`). Typed errors make resolution failures
explicit.

**Findings:**

- There is **no composition root**: nothing registers the runtime components,
  port adapters, or engines into a `Container` for the running app.
- `app/api/interfaces.py` declares a `DependencyProvider` protocol but no
  implementation exists.
- `config/interfaces.py` declares a `SettingsFactory` protocol with no
  concrete factory.

## 5. Separation of Responsibilities

**Verdict: Boundaries are well drawn; some layers are empty scaffolds.**

- Infrastructure vs orchestration: `app/runtime/` (engine infrastructure) and
  `app/pipelines/` (step orchestration) are cleanly separated.
- Domain vs infrastructure: `app/core/` depends on nothing; `shared/` is
  framework-free.
- Configuration vs behavior: `config/` holds settings only.

**Findings:**

- `app/application/` and `app/api/` are scaffolds with protocols but no
  concrete behavior — responsibilities are declared, not discharged.
- `training/` (service root) is reserved; no training scripts exist yet.

## 6. Coupling

**Verdict: Low coupling within the tested runtime; the app layer is
disconnected from it.**

- Engines decouple from each other via the `EventBus` (publish/subscribe) and
  `CommandBus` (single-handler dispatch); handlers are isolated so failures do
  not cascade (`app/runtime/event_bus.py`, `app/runtime/command_bus.py`).
- `LifecycleCoordinator` aggregates per-engine failures (`LifecycleResult`)
  and stops engines in reverse start order.
- Pipelines are decoupled from engines through the `PipelineStep` protocol;
  the `PipelineManager` never knows concrete step types.

**Findings:**

- The runtime/pipelines layer is decoupled but **not connected** to the
  application, so runtime behavior cannot currently influence API behavior.
- Engine contracts couple to nonexistent `IRepository`/`IController` symbols,
  coupling them to modules that do not exist (see gated defects).

## 7. Scalability

**Verdict: Asynchronous, concurrency-aware primitives; no production backend.**

- The buses are fully async with internal `asyncio.Lock` protection
  (`event_bus.py`, `command_bus.py`).
- `PipelineManager` serializes run registration with a lock and supports
  cooperative cancellation.
- `PipelineSettings` exposes batch size, worker count, and model timeout
  knobs (`config/settings.py`).

**Findings:**

- `Container` singletons are in-process only; no cross-process sharing or
  backpressure is present.
- No distributed transport is wired (Redis/MinIO/model backends are not yet
  connected through adapters).
- The `benchmark` and `stress` test categories added by this change now give
  reproducible measurements of the in-process hot paths.

## 8. Maintainability

**Verdict: Strong conventions; two unimportable modules degrade it.**

- Typed exception hierarchy (`shared/exceptions.py`, `app/runtime/exceptions.py`,
  `app/pipelines/exceptions.py`) with structured error codes.
- Dataclass results make outcomes inspectable: `LifecycleResult`,
  `PipelineRunResult`, `MessageRecord`.
- Documentation: `ARCHITECTURE.md` and this audit; a service `README.md` was
  added by this change.

**Findings:**

- `app.engines` and `app/core/domain/patterns/specifications.py` cannot be
  imported, so tooling, static analysis, and tests cannot see them (see gated
  defects).
- `pydantic-settings` was required by `config/settings.py` but undeclared; it
  is now declared in `requirements-dev.txt`.

## 9. Testability

**Verdict: Runtime/pipelines/shared are fully testable headless; engines,
API, and application are not — until the gated fixes land.**

- Runtime and pipelines are dependency-light and async, so they run headless
  with no Redis/MinIO/model backends.
- This change adds a marker-driven test pyramid (`unit`, `integration`,
  `performance`, `benchmark`, `stress`) with shared fixtures in
  `tests/conftest.py` and real in-process port adapters in `tests/adapters/`
  that satisfy the `runtime_checkable` protocol checks.
- Coverage is opt-in: `python -m pytest -m "unit or integration" --cov=app
  --cov=shared --cov=config --cov-fail-under=<N>`.

**Findings:**

- Engines, `app/api`, and `app/application` are untestable until the
  approval-gated repairs below are approved and implemented.
- Sample tests cover importable modules only (runtime, pipelines, shared,
  config); engine/API/application suites are future work gated on those fixes.

---

## Approval-gated improvements

These four defects modify structure or logic and therefore **require explicit
approval** before being fixed. Each should be tracked as its own change.
This change does **not** modify them.

### D1. `app.engines` is unimportable

- **Evidence**: `python -c "import app.engines"` fails with
  `ModuleNotFoundError: No module named 'app.engines.detection.shared'`.
- **Root cause**: contract modules use `...shared.interfaces` relative imports
  that resolve to a nonexistent sibling package (e.g.
  `app/engines/detection/contracts/interfaces/detection_engine.py` imports
  `from ...shared.interfaces import IEngine`, which walks up to
  `app/engines/detection.shared` instead of `shared`).
- **Impact**: five engines also reference nonexistent symbols —
  `IRepository` in `comparison`, `training`, `quality`, `assistant`, `learning`
  repositories, and `IController` in their controllers — so no engine contract
  can be imported, analyzed, or tested.
- **Suggested fix**: correct the relative imports to target `shared`/the
  intended contracts, and either create or remove the referenced
  `IRepository`/`IController` abstractions.

### D2. `app/core/domain/patterns/specifications.py` is unimportable

- **Evidence**: `python -c "import app.core.domain.patterns.specifications"`
  fails with
  `TypeError: @runtime_checkable can be only applied to protocol classes, got <class '...Specification'>`.
- **Root cause**: `@runtime_checkable` is applied to a non-protocol class, and
  the file additionally lacks the `dataclass` import it uses.
- **Impact**: the specification pattern is unavailable to domain code; the
  module cannot be covered by tests.
- **Suggested fix**: drop the invalid decorator (or make the class a proper
  `Protocol`), add the missing `dataclass` import, and add a unit test.

### D3. Runtime and pipelines are not wired into the application

- **Evidence**: `app/main.py` does not construct or reference the
  `Container`, `EngineRegistry`, `EventBus`, `CommandBus`,
  `LifecycleCoordinator`, or `PipelineManager`; no engine is registered and no
  pipeline is built at startup.
- **Impact**: the runtime is standalone infrastructure; API behavior is
  independent of it, and `/analyze` cannot call any engine or pipeline.
- **Suggested fix**: add a composition root in `app/main.py` that resolves
  settings, registers port adapters and engines in the container/registry, and
  connects the buses; implement the `DependencyProvider` protocol.

### D4. `app/api`, `app/application`, and `config.interfaces` are scaffolds

- **Evidence**: `app/api/interfaces.py` declares `MiddlewareFactory` and
  `DependencyProvider` protocols with no implementations; `app/application/`
  has no concrete use cases; `config/interfaces.py` declares a `SettingsFactory`
  protocol with no factory; the `/analyze` endpoint is a stub.
- **Impact**: the HTTP layer cannot serve real requests; there is no concrete
  use-case layer between the API and the runtime.
- **Suggested fix**: implement the use cases against the ports, provide the
  concrete `DependencyProvider` and `SettingsFactory`, and replace the
  `/analyze` stub with a real pipeline invocation.

---

*Generated as part of the `vision-ai-test-infrastructure` change. The four
defects above are intentionally left unfixed pending approval.*
