## Why

The vision-ai service already has a complete protocol-driven runtime (`app/runtime/`, `app/pipelines/`, `shared/ports.py`) and 11 engine contract packages, but there is no comprehensive test infrastructure protecting that architecture: no unified unit/integration test setup, no performance, benchmark, or stress harnesses, and no single README explaining how the layers fit together. An architectural audit also found that the runtime is entirely disconnected from the running application and that two modules are currently unimportable. This change establishes the testing and documentation infrastructure so the architecture can be verified, benchmarked, and evolved safely.

## What Changes

- Add a full test pyramid infrastructure under `tests/` with four categories — unit, integration, performance (incl. benchmark), and stress — plus marker-based selection so each can run independently.
- Add test tooling configuration: `pytest.ini`, `tests/conftest.py`, `requirements-dev.txt`, and shared fixtures/mocks.
- Add in-process, dependency-free adapters for the integration ports (`StoragePort`, `MessageBrokerPort`, `LoggingPort`, `TelemetryPort`, `MetricsPort`, `ComputeRuntimePort`) so integration tests require no external services (no Redis, MinIO, or model backends).
- Add benchmark and stress harnesses with sample tests proving the infrastructure works end-to-end.
- Create `services/vision-ai/README.md` documenting the general architecture, module responsibilities, relationships between engines, the full pipeline flow, best practices, and future extension points.
- Create `docs/ARCHITECTURE_AUDIT.md` with the complete audit (Clean Architecture, DDD, SOLID, DI, separation of responsibilities, coupling, scalability, maintainability, testability).
- **No functional changes, no new runtime dependencies, no modifications to other projects.** This change only adds test infrastructure and documentation.

> **Pending approval — NOT part of this change.** The audit detected important architectural defects that modify structure/logic and therefore require explicit approval before being fixed (see design.md and docs/ARCHITECTURE_AUDIT.md):
> 1. `app.engines` is currently **unimportable** (broken `...shared` relative imports; 5 engines reference nonexistent `IRepository`/`IController` symbols).
> 2. `app/core/domain/patterns/specifications.py` is **unimportable** (decorator misuse + missing `dataclass` import).
> 3. The runtime and pipelines are **not wired** into `app/main.py` or any engine — they are standalone infrastructure.
> 4. `app/api`, `app/application`, and `config.interfaces` are protocol scaffolds with no concrete wiring (no `DependencyProvider` implementation, no use-case implementations, `/analyze` is a stub).

## Capabilities

### New Capabilities
- `test-infrastructure`: Marker-driven test pyramid (unit, integration, performance/benchmark, stress) for the vision-ai service, with shared fixtures, port adapters, and reproducible benchmark/stress harnesses.

### Modified Capabilities
- None. No spec-level behavior of the service changes.

## Impact

- **Code**: new files only — `tests/unit/`, `tests/integration/`, `tests/performance/`, `tests/benchmarks/`, `tests/stress/`, `tests/conftest.py`, `tests/adapters/`, `pytest.ini`, `requirements-dev.txt`, `README.md`, `docs/ARCHITECTURE_AUDIT.md`. No existing module is modified.
- **APIs**: none. Existing engine contracts, DTOs, and the public service surface stay untouched.
- **Dependencies**: test-only dev dependencies (`pytest`, `pytest-asyncio`, `pytest-cov`, `pytest-benchmark`) added to `requirements-dev.txt`. No runtime dependencies change.
- **Systems**: test tooling and documentation only; no deployment or runtime behavior change.
