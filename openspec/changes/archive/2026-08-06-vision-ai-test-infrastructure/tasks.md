## 1. Test tooling configuration

- [x] 1.1 Create `requirements-dev.txt` declaring `pytest`, `pytest-asyncio`, `pytest-cov`, `pytest-benchmark`, and `pydantic-settings`; leave `requirements.txt` untouched
- [x] 1.2 Create `pytest.ini` registering the `unit`, `integration`, `performance`, `benchmark`, and `stress` markers, defaulting the run to the fast verification set (unit + integration) and excluding the expensive categories unless explicitly selected
- [x] 1.3 Tag existing runtime/pipeline/port tests (`test_container.py`, `test_engine_registry.py`, `test_event_bus.py`, `test_command_bus.py`, `test_lifecycle.py`, `test_pipelines.py`, `test_ports.py`) with the appropriate markers so they participate in the pyramid

## 2. Shared fixtures and in-process port adapters

- [x] 2.1 Create `tests/conftest.py` with shared fixtures (test settings, empty container, engine registry, event bus, command bus, pipeline registry/manager) that return a fresh instance per test
- [x] 2.2 Create `tests/adapters/` with in-process `StoragePort` and `MessageBrokerPort` implementations using isolated in-memory state per instance
- [x] 2.3 Create in-process `LoggingPort`, `TelemetryPort`, `MetricsPort`, and `ComputeRuntimePort` adapters in `tests/adapters/`
- [x] 2.4 Provide a factory/helper for constructing isolated adapter instances so state never leaks between tests

## 3. Unit test infrastructure

- [x] 3.1 Create `tests/unit/` with a representative sample unit test targeting importable modules (runtime/pipelines/shared), fully isolated and deterministic
- [x] 3.2 Verify the unit category runs headless with no network access and completes quickly

## 4. Integration test infrastructure

- [x] 4.1 Create `tests/integration/` with an integration test composing the container, engine registry, and event/command buses together with adapter-backed ports
- [x] 4.2 Add an integration test that registers a pipeline in the registry and executes it through the manager, substituting in-process adapters for external boundaries
- [x] 4.3 Verify the integration category runs successfully with no Redis, MinIO, or model backend present

## 5. Performance test infrastructure

- [x] 5.1 Create `tests/performance/` with latency and throughput measurements driven by environment-configurable thresholds (lenient defaults)
- [x] 5.2 Verify a performance test fails when latency exceeds its configured threshold and reports observed vs expected values

## 6. Benchmark infrastructure

- [x] 6.1 Create `tests/benchmarks/` with benchmark tests for container resolve, event publish, command dispatch, and pipeline execute using fixed-size synthetic workloads
- [x] 6.2 Verify benchmarks record latency statistics including percentiles without imposing threshold assertions, and are excluded from the default run

## 7. Stress test infrastructure

- [x] 7.1 Create `tests/stress/` with an `asyncio`-based concurrent-load stress test exercising the in-process buses and pipeline manager over a configurable duration
- [x] 7.2 Verify the stress test reports error rate and fails when stability is exceeded, and is excluded from the default run

## 8. Documentation

- [x] 8.1 Create `services/vision-ai/README.md` covering general architecture, responsibility of each module, relationships between engines, the full pipeline flow, best practices, and future extension points
- [x] 8.2 Create `docs/ARCHITECTURE_AUDIT.md` with the complete 9-point audit (Clean Architecture, DDD, SOLID, DI, separation of responsibilities, coupling, scalability, maintainability, testability) and an "approval-gated improvements" section listing the four defects found

## 9. Verification

- [x] 9.1 Run the default suite (unit + integration) and confirm all tests pass
- [x] 9.2 Run the performance, benchmark, and stress categories via marker selection and confirm they pass
- [x] 9.3 Confirm no existing module was modified, `requirements.txt` is unchanged, and the audit's approval-gated defects were not touched
