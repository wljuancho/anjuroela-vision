## Purpose

Provides the runtime for declaratively composing, registering, and executing pipelines that orchestrate AI engine steps with shared context and lifecycle management.

## ADDED Requirements

### Requirement: Pipeline definition
The system SHALL allow pipelines to be defined as an ordered sequence of steps, where each step executes against the pipeline's shared context.

#### Scenario: Define pipeline
- **WHEN** a pipeline is created from a set of steps
- **THEN** the pipeline MUST expose the ordered list of steps and a unique pipeline identifier

#### Scenario: Step output feeding
- **WHEN** a step completes successfully
- **THEN** the pipeline MUST make the step output available to subsequent steps through the shared context

### Requirement: Pipeline builder
The system SHALL provide a pipeline builder that constructs pipelines declaratively.

#### Scenario: Compose pipeline
- **WHEN** steps are appended through the builder
- **THEN** the builder MUST return a ready-to-register pipeline definition preserving step order

#### Scenario: Invalid step
- **WHEN** a step is added that is not a valid pipeline step
- **THEN** the builder MUST reject the step and raise a typed validation error

#### Scenario: Build without steps
- **WHEN** a build is requested for a pipeline with no steps
- **THEN** the builder MUST raise a typed validation error

### Requirement: Pipeline context
The system SHALL provide a pipeline context carrying shared state, a correlation identifier, and cancellation support for the duration of a pipeline run.

#### Scenario: Context creation
- **WHEN** a pipeline execution starts
- **THEN** the system MUST create a fresh context with a unique correlation identifier for that run

#### Scenario: Shared state access
- **WHEN** a step stores data in the context
- **THEN** later steps MUST be able to read that data by key

#### Scenario: Cancellation
- **WHEN** a pipeline run is cancelled
- **THEN** the context MUST signal cancellation to all executing steps

### Requirement: Pipeline registry
The system SHALL provide a registry for registering and resolving pipelines by name.

#### Scenario: Register pipeline
- **WHEN** a pipeline is registered
- **THEN** the registry MUST store it under its name for later resolution

#### Scenario: Resolve pipeline
- **WHEN** a pipeline is requested by name
- **THEN** the registry MUST return the registered pipeline

#### Scenario: Unknown pipeline
- **WHEN** a pipeline is requested by a name that is not registered
- **THEN** the system MUST raise a typed not-found error

#### Scenario: Duplicate registration
- **WHEN** a pipeline is registered under a name that already exists
- **THEN** the registry MUST raise a typed conflict error

### Requirement: Pipeline manager
The system SHALL provide a pipeline manager that executes and manages the lifecycle of registered pipelines.

#### Scenario: Execute pipeline
- **WHEN** a registered pipeline is executed
- **THEN** the manager MUST run each step in order using a fresh context and return the final run result

#### Scenario: Step failure
- **WHEN** a step fails during execution
- **THEN** the manager MUST abort the run, propagate a typed pipeline error with the failing step, and NOT execute remaining steps

#### Scenario: Pipeline status
- **WHEN** pipeline status is queried
- **THEN** the manager MUST report whether each registered pipeline is idle or running

#### Scenario: Stop pipeline
- **WHEN** a running pipeline is stopped
- **THEN** the manager MUST request cancellation and mark the run as stopped
