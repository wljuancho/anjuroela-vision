## ADDED Requirements

### Requirement: Counting Engine Interface Contract
The system SHALL provide an `ICountingEngine` interface defining core object counting and statistics operations.

#### Scenario: Interface definition
- **WHEN** a developer implements a counting engine
- **THEN** the implementation MUST satisfy the `ICountingEngine` interface

#### Scenario: Count objects by category
- **WHEN** a counting input is provided with detected objects and counting criteria
- **THEN** the engine MUST return counts grouped by category with confidence scores

#### Scenario: Compute statistics
- **WHEN** counting completes successfully
- **THEN** the engine MUST compute statistical summaries including total count, category distribution, and density metrics

### Requirement: Counting Input DTO
The system SHALL define a `CountingInput` DTO containing objects to count and counting criteria.

#### Scenario: DTO construction
- **WHEN** a counting request is initiated
- **THEN** the system MUST accept a `CountingInput` with detected objects list, counting criteria (category filters, spatial regions, confidence threshold), and optional time window

#### Scenario: Category filter application
- **WHEN** category filters are specified in the counting criteria
- **THEN** the system MUST restrict counting to objects matching the specified categories only

#### Scenario: Spatial region filtering
- **WHEN** spatial regions (bounding zones) are defined in the counting criteria
- **THEN** the system MUST count only objects whose centroids fall within the specified regions

#### Scenario: Confidence threshold filtering
- **WHEN** a minimum confidence threshold is specified
- **THEN** the system MUST exclude objects with confidence below the threshold from the count

### Requirement: Counting Output DTO
The system SHALL define a `CountingOutput` DTO containing count results, statistics, and trends.

#### Scenario: Output format
- **WHEN** counting completes successfully
- **THEN** the system MUST return a `CountingOutput` with category counts, total count, and per-category breakdowns

#### Scenario: Statistics inclusion
- **WHEN** counting output is generated
- **THEN** the output MUST include statistical metrics such as mean, variance, and density per spatial region

#### Scenario: Trend data
- **WHEN** historical count data is available
- **THEN** the output MUST include trend indicators showing count changes over the configured time window

#### Scenario: Empty count result
- **WHEN** no objects match the counting criteria
- **THEN** the system MUST return a `CountingOutput` with zero counts and empty statistics without raising an error

### Requirement: Counting Events
The system SHALL publish `CountingStarted`, `CountingCompleted`, and `ThresholdReached` events.

#### Scenario: Event publication
- **WHEN** counting starts or completes
- **THEN** the system MUST publish the corresponding event with input metadata and result summary

#### Scenario: Counting started payload
- **WHEN** counting begins processing
- **THEN** the `CountingStarted` event MUST include the input identifier and counting criteria summary

#### Scenario: Counting completed payload
- **WHEN** counting finishes successfully
- **THEN** the `CountingCompleted` event MUST include the input identifier, total count, category breakdown, and processing duration

#### Scenario: Threshold reached notification
- **WHEN** a category count reaches or exceeds a configured threshold
- **THEN** the system MUST publish a `ThresholdReached` event with the category, current count, and threshold value

### Requirement: Counting Exceptions
The system SHALL define `CountingException` hierarchy for error handling.

#### Scenario: Exception handling
- **WHEN** counting fails due to invalid input or processing error
- **THEN** the system MUST throw a typed counting exception

#### Scenario: Invalid criteria
- **WHEN** the counting criteria contains conflicting or invalid parameters
- **THEN** the system MUST throw a `CountingCriteriaException`

#### Scenario: Empty input rejection
- **WHEN** the counting input contains a null or empty objects list
- **THEN** the system MUST throw a `CountingInputException`

#### Scenario: Recovery from transient failure
- **WHEN** a transient error occurs during counting
- **THEN** the system MUST throw a recoverable counting exception allowing retry

### Requirement: Counting Repository Interface
The system SHALL provide an `ICountingRepository` interface for persisting counting history.

#### Scenario: Count history persistence
- **WHEN** a counting cycle completes
- **THEN** the system MUST use the repository interface to persist count history entries with timestamps

#### Scenario: Count history retrieval by time range
- **WHEN** historical count data is requested for a time range
- **THEN** the repository MUST return all count records within the specified period

#### Scenario: Count history retrieval by category
- **WHEN** historical count data is requested for a specific category
- **THEN** the repository MUST return the full history of counts for that category

#### Scenario: Threshold configuration persistence
- **WHEN** threshold configurations are created or updated
- **THEN** the system MUST use the repository interface to persist threshold settings per category

### Requirement: Counting Controller Interface
The system SHALL provide an `ICountingController` interface for orchestrating counting operations.

#### Scenario: Controller orchestration
- **WHEN** a counting workflow is triggered
- **THEN** the controller MUST coordinate engine, repository, and event publishing

#### Scenario: Counting history loading
- **WHEN** a counting request arrives
- **THEN** the controller MUST load previous count history from the repository for trend computation before invoking the engine

#### Scenario: Event lifecycle management
- **WHEN** a counting workflow executes
- **THEN** the controller MUST publish `CountingStarted` before engine invocation and `CountingCompleted` after successful completion

#### Scenario: Threshold evaluation after counting
- **WHEN** counting completes and thresholds are configured
- **THEN** the controller MUST evaluate threshold conditions and publish `ThresholdReached` events as applicable
