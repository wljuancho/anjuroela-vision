## Purpose

Provides a marker-driven test pyramid for the vision-ai service — unit, integration, performance, benchmark, and stress categories — with shared fixtures, in-process port adapters, and reproducible harnesses so the architecture can be verified without external services.

## ADDED Requirements

### Requirement: Test category selection
The test infrastructure SHALL allow each test category (unit, integration, performance, benchmark, stress) to be selected and run independently.

#### Scenario: Select a category
- **WHEN** a runner selects a single test category
- **THEN** only tests belonging to that category MUST execute

#### Scenario: Select multiple categories
- **WHEN** a runner selects more than one test category
- **THEN** the union of the selected categories MUST execute in a single run

#### Scenario: Default selection
- **WHEN** a run is started without an explicit category
- **THEN** it MUST execute the fast verification set (unit and integration) and exclude expensive categories such as benchmark and stress

### Requirement: Unit test infrastructure
The system SHALL provide a unit test environment for testing individual components in isolation.

#### Scenario: Isolated component test
- **WHEN** a unit test runs
- **THEN** it MUST execute against a single component with all collaborators stubbed or mocked

#### Scenario: Deterministic execution
- **WHEN** a unit test runs repeatedly
- **THEN** it MUST be deterministic and independent of machine state, wall-clock timing, or external services

#### Scenario: No external dependencies
- **WHEN** the unit test category is executed
- **THEN** it MUST require no network access and no running external services

### Requirement: Integration test infrastructure
The system SHALL provide an integration test environment that exercises real in-process components together.

#### Scenario: Component wiring
- **WHEN** an integration test runs
- **THEN** it MUST exercise real in-process components (registry, buses, container, pipeline manager) composed together, with only external boundaries replaced by in-process adapters

#### Scenario: Port adapter substitution
- **WHEN** a component depends on an integration port (storage, broker, compute, logging, telemetry, metrics)
- **THEN** the integration test MUST substitute an in-process adapter implementing the port, requiring no external services

#### Scenario: External service independence
- **WHEN** the integration test category is executed
- **THEN** it MUST run successfully with no Redis, MinIO, or model backend present

### Requirement: Performance test infrastructure
The system SHALL provide a performance test environment that measures latency and throughput against defined thresholds.

#### Scenario: Latency measurement
- **WHEN** a performance test executes an operation
- **THEN** it MUST measure the operation latency and compare it against a configured threshold

#### Scenario: Throughput measurement
- **WHEN** a performance test executes a workload
- **THEN** it MUST measure throughput (operations per time unit) and report it

#### Scenario: Threshold failure
- **WHEN** measured latency exceeds its configured threshold
- **THEN** the performance test MUST fail with a clear report of observed versus expected values

### Requirement: Benchmark test infrastructure
The system SHALL provide a benchmark environment that records reproducible performance measurements for comparison across runs.

#### Scenario: Metric recording
- **WHEN** a benchmark runs
- **THEN** it MUST record latency statistics including percentiles for the benchmarked operations

#### Scenario: Run-to-run reproducibility
- **WHEN** the same benchmark executes on the same environment
- **THEN** the recorded metrics MUST be reproducible within a defined tolerance

#### Scenario: Independent of assertions
- **WHEN** a benchmark executes
- **THEN** it MUST record metrics without imposing threshold assertions, so results can be compared over time

### Requirement: Stress test infrastructure
The system SHALL provide a stress test environment that applies sustained or concurrent load and reports stability.

#### Scenario: Sustained load
- **WHEN** a stress test runs
- **THEN** it MUST apply sustained or concurrent load over a defined duration

#### Scenario: Stability monitoring
- **WHEN** load is applied
- **THEN** the stress test MUST monitor error rate and report whether the system remained stable

#### Scenario: Failure reporting
- **WHEN** the system exhibits instability during a stress test
- **THEN** the stress test MUST fail and report the observed error rate

### Requirement: Shared fixtures and adapters
The test infrastructure SHALL provide reusable shared fixtures, mocks, and in-process adapters for the integration ports.

#### Scenario: Reusable test doubles
- **WHEN** a test needs a port implementation
- **THEN** it MUST be able to obtain a shared, preconfigured in-process implementation of that port

#### Scenario: Deterministic adapter behavior
- **WHEN** a shared adapter is used across tests
- **THEN** each test MUST receive an isolated instance so state does not leak between tests

### Requirement: Coverage measurement
The test infrastructure SHALL measure and report code coverage for the verification categories.

#### Scenario: Coverage report
- **WHEN** the unit or integration category is executed with coverage enabled
- **THEN** the infrastructure MUST produce a coverage report scoped to the service source

#### Scenario: Coverage threshold
- **WHEN** coverage is below a configured minimum
- **THEN** the run MUST fail and report the shortfall
