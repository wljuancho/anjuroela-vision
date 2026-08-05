## ADDED Requirements

### Requirement: Comparison Engine Interface Contract
The system SHALL provide an `IComparisonEngine` interface defining visual comparison and diff operations between two images or frames.

#### Scenario: Interface definition
- **WHEN** a developer implements a comparison engine
- **THEN** the implementation MUST satisfy the `IComparisonEngine` interface

#### Scenario: Compare two images
- **WHEN** a comparison input is provided with two image references and comparison parameters
- **THEN** the engine MUST analyze both images and return a comparison output with similarity score, diff regions, and change detection results

#### Scenario: Identical images
- **WHEN** both input images are pixel-identical
- **THEN** the engine MUST return a similarity score of 1.0 and an empty diff regions list

### Requirement: Comparison Input DTO
The system SHALL define a `ComparisonInput` DTO containing two image/frame references and comparison parameters.

#### Scenario: DTO construction
- **WHEN** a comparison request is initiated
- **THEN** the system MUST accept a `ComparisonInput` with a source image reference, a target image reference, and comparison parameters (algorithm, sensitivity threshold, region of interest)

#### Scenario: Invalid source image
- **WHEN** the source image reference is null or points to a non-existent resource
- **THEN** the system MUST reject the input and raise a validation error before engine invocation

#### Scenario: Invalid target image
- **WHEN** the target image reference is null or points to a non-existent resource
- **THEN** the system MUST reject the input and raise a validation error before engine invocation

#### Scenario: Region of interest filtering
- **WHEN** a region of interest is specified in the comparison parameters
- **THEN** the engine MUST restrict comparison to the specified region only

### Requirement: Comparison Output DTO
The system SHALL define a `ComparisonOutput` DTO containing similarity score, diff regions, and change detection results.

#### Scenario: Output format
- **WHEN** comparison completes successfully
- **THEN** the system MUST return a `ComparisonOutput` with overall similarity score (0.0 to 1.0), list of diff regions (each with bounding box, area, and severity), and boolean change detection flag

#### Scenario: Similar images below threshold
- **WHEN** two images are visually similar but differ slightly
- **THEN** the output MUST include a high similarity score, a non-empty diff regions list, and the change detection flag set to false

#### Scenario: Significantly different images
- **WHEN** two images differ substantially
- **THEN** the output MUST include a low similarity score, multiple diff regions, and the change detection flag set to true

#### Scenario: Empty diff regions
- **WHEN** no meaningful differences are detected between images
- **THEN** the system MUST return a `ComparisonOutput` with a similarity score near 1.0 and an empty diff regions list

### Requirement: Comparison Events
The system SHALL publish `ComparisonStarted` and `ComparisonCompleted` events.

#### Scenario: Event publication
- **WHEN** comparison starts or completes
- **THEN** the system MUST publish the corresponding event

#### Scenario: Comparison started payload
- **WHEN** comparison begins processing
- **THEN** the `ComparisonStarted` event MUST include the input identifier and source/target image references

#### Scenario: Comparison completed payload
- **WHEN** comparison finishes successfully
- **THEN** the `ComparisonCompleted` event MUST include the input identifier, similarity score, diff region count, and processing duration

### Requirement: Comparison Exceptions
The system SHALL define `ComparisonException` hierarchy for error handling.

#### Scenario: Exception handling
- **WHEN** comparison fails due to invalid input or processing error
- **THEN** the system MUST throw a typed comparison exception

#### Scenario: Mismatched image dimensions
- **WHEN** the source and target images have different dimensions and no resizing is configured
- **THEN** the system MUST throw a `ComparisonInputException`

#### Scenario: Image format mismatch
- **WHEN** the input images are in incompatible formats that cannot be compared
- **THEN** the system MUST throw a `ComparisonInputException`

#### Scenario: Recovery from transient failure
- **WHEN** a transient error occurs during comparison
- **THEN** the system MUST throw a recoverable comparison exception allowing retry

### Requirement: Comparison Repository Interface
The system SHALL provide an `IComparisonRepository` interface for persisting comparison history.

#### Scenario: Comparison result persistence
- **WHEN** a comparison cycle completes
- **THEN** the system MUST use the repository interface to persist the comparison result including input references, output DTO, and timestamp

#### Scenario: Comparison history retrieval by input
- **WHEN** historical comparison data is requested by input identifier
- **THEN** the repository MUST return all comparison results associated with that input

#### Scenario: Comparison history retrieval by time range
- **WHEN** historical comparison data is requested for a time range
- **THEN** the repository MUST return all comparison results within the specified time range

### Requirement: Comparison Controller Interface
The system SHALL provide an `IComparisonController` interface for orchestrating comparison operations.

#### Scenario: Controller orchestration
- **WHEN** a comparison workflow is triggered
- **THEN** the controller MUST coordinate engine, repository, and event publishing

#### Scenario: Event lifecycle management
- **WHEN** a comparison workflow executes
- **THEN** the controller MUST publish `ComparisonStarted` before engine invocation and `ComparisonCompleted` after successful completion

#### Scenario: Result persistence after comparison
- **WHEN** comparison completes successfully
- **THEN** the controller MUST persist the comparison result via the repository before publishing the completed event
