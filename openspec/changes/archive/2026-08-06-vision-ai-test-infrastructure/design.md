## Context

The vision-ai service (FastAPI) has a complete but disconnected infrastructure: `app/runtime/` (Container, EngineRegistry, EventBus, CommandBus, LifecycleCoordinator), `app/pipelines/` (builder/context/registry/manager), `shared/ports.py` protocol contracts, and 11 `app/engines/` contract packages. Existing tests cover runtime, pipelines, and port purity only. See proposal.md - Why for motivation and the audit summary. Key constraints that shape this design:

- Only `services/vision-ai/` may be touched; no other project, no functional code, no new runtime dependencies.
- The audit found `app.engines` and `app/core/domain/patterns/specifications.py` are currently **unimportable**; fixing them is approval-gated and **not** part of this change.
- The environment runs Python 3.14 with `pytest 9.1.1` and `pytest-asyncio 1.4.0` installed globally but not declared; `config/settings.py` needs `pydantic-settings`, also undeclared.

## Goals / Non-Goals

**Goals:**
- A marker-driven test pyramid (unit, integration, performance, benchmark, stress) that runs without external services (no Redis/MinIO/model backends).
- Reusable shared fixtures and in-process port adapters so tests stay deterministic and isolated per test.
- Benchmark and stress harnesses that are reproducible and standard-library-driven.
- A main `README.md` and a `docs/ARCHITECTURE_AUDIT.md` capturing architecture and the full 9-point audit.

**Non-Goals:**
- No fixes to `app.engines`, `specifications.py`, or any wiring into `main.py` — all approval-gated improvements are documented but not implemented.
- No full test suites for every module — the deliverable is infrastructure plus representative sample tests proving it works.
- No CI configuration changes and no changes outside `services/vision-ai/`.

## Decisions

### 1. Marker-driven category layout with a root `conftest.py`
Tests live under `tests/{unit,integration,performance,benchmarks,stress}/` with `pytest.ini` declaring `unit`, `integration`, `performance`, `benchmark`, and `stress` markers and defaulting to running only fast categories. The default run executes unit + integration; expensive categories are excluded unless explicitly selected (e.g. `-m benchmark`).
*Alternative:* separate `tox`/`nox` environments per category — rejected: adds a tooling layer and matrix overhead for a single service; markers + `-m` give the same isolation with less machinery.

### 2. Declared dev dependencies in `requirements-dev.txt`
`pytest`, `pytest-asyncio`, `pytest-cov`, `pytest-benchmark` (and `pydantic-settings` pinned to what `config/settings.py` already requires) go in a new `requirements-dev.txt`. `requirements.txt` stays untouched.
*Alternative:* adding test deps to `requirements.txt` — rejected: pollutes runtime image; dev deps stay separate so production installs stay lean.

### 3. In-process port adapters under `tests/adapters/`
Implement every integration port (`StoragePort`, `MessageBrokerPort`, `LoggingPort`, `TelemetryPort`, `MetricsPort`, `ComputeRuntimePort`) as lightweight in-process classes with isolated per-instance state (in-memory dict buffers), mirroring the existing `tests/mocks/` style but as real protocol implementations rather than `MagicMock`. This satisfies the integration spec requirement (substitute in-process adapters, no external services) without new dependencies.
*Alternative:* continue with `MagicMock` only — rejected: real adapters exercise the protocol shape and catch signature drift, which mocks miss.

### 4. Benchmarks via the benchmark plugin, scoped to deterministic workloads
Use `pytest-benchmark` for micro-benchmarks of the runtime (container resolve, event publish, command dispatch, pipeline execute) over fixed-size synthetic workloads, with `benchmark` marker so they never run in the default suite.
*Alternative:* hand-rolled `time.perf_counter` loop — rejected: the plugin gives percentiles, per-run isolation, and run-to-run comparison out of the box.

### 5. Performance tests with configurable thresholds, benchmark-only metrics otherwise
Performance tests (`performance` marker) assert latency/throughput against thresholds read from environment variables (defaults set so they pass on CI-class hardware), per the spec's threshold-failure scenario. Benchmark tests deliberately do not assert; they only record, per the spec's "independent of assertions" scenario.
*Alternative:* single combined harness — rejected: the spec distinguishes measuring-with-threshold (performance) from recording-without-assertion (benchmark); two categories keep those contracts explicit.

### 6. Stress harness with `asyncio` concurrency, standard library only
Stress tests (`stress` marker) build on `asyncio` (`gather`/`Semaphore`) to apply concurrent load to the in-process buses and pipeline manager over a short configurable duration, asserting stability (zero or bounded errors) and reporting error rate. No locust/artillery dependency.
*Alternative:* external load tool — rejected: adds heavy dependencies and needs a running server, while the in-process runtime is the current test surface.

### 7. Coverage gate configurable and off by default
`pytest.ini` registers `cov` flags and a coverage fail-under threshold that can be enabled via `requirements-dev.txt` tooling; the default fast run does not fail on coverage so infra adoption is frictionless, while CI can opt into the gate via a documented command.
*Alternative:* hard gate in default run — rejected: would block incremental adoption given engines/core are currently untestable.

### 8. Documentation structure
`README.md` (service root) covers architecture, module responsibilities, engine relationships, pipeline flow, best practices, and extension points. `docs/ARCHITECTURE_AUDIT.md` contains the full 9-point audit with evidence (file references) and an "Approval-gated improvements" section listing the four defects found, so each can be approved and tracked as its own change.

## Risks / Trade-offs

- **Sample tests can only cover importable modules** (runtime, pipelines, shared, core except `specifications`) → engine/API/application tests remain future work; documented as gated on approving the `app.engines` fix.
- **Performance/stress thresholds are environment-sensitive** → thresholds are environment-configurable with lenient defaults, and benchmark/stress are excluded from the default run.
- **In-process adapters can mask real backend behavior** → adapters implement the exact protocol signatures and the integration suite is the boundary that swaps them for real adapters later; documented in the README.
- **New dev dependencies increase toolchain surface** → confined to `requirements-dev.txt`; the runtime `requirements.txt` is unchanged and production installs are unaffected.

## Migration Plan

- Additive only: new directories, config files, and docs. No existing file is modified.
- Rollback: delete `requirements-dev.txt`, `pytest.ini`, `tests/{unit,integration,performance,benchmarks,stress}/`, `tests/adapters/`, `README.md`, and `docs/ARCHITECTURE_AUDIT.md`; nothing in the runtime depends on them.
- Existing tests (`test_container.py`, `test_pipelines.py`, etc.) remain where they are and are tagged with the appropriate markers so they participate in the new pyramid.

## Open Questions

- None blocking. Threshold defaults and coverage fail-under values are intentionally lenient and environment-overridable; they can be tightened later without touching specs or the task breakdown.
