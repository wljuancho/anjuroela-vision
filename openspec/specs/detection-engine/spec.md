### Requirement: Detection Engine Interface Contract
The system SHALL provide an `IDetectionEngine` interface defining core detection operations.

#### Scenario: Interface definition
- **WHEN** a developer implements a detection engine
- **THEN** the implementation MUST satisfy the `IDetectionEngine` interface

### Requirement: Detection Input DTO
The system SHALL define a `DetectionInput` DTO containing frame data and configuration, including an optional raw frame payload so real detection engines can receive pixel data while headless/stub engines remain valid.

#### Scenario: DTO construction
- **WHEN** a detection request is initiated
- **THEN** the system MUST accept a `DetectionInput` with frame reference and detection parameters

#### Scenario: Optional raw frame payload
- **WHEN** a real detection engine requires pixel data
- **THEN** the `DetectionInput` MUST accept an optional raw frame payload in addition to the frame reference, and the DTO MUST remain fully valid when the payload is omitted

### Requirement: Detection Output DTO
The system SHALL define a `DetectionOutput` DTO containing detected objects with bounding boxes and confidence scores.

#### Scenario: Output format
- **WHEN** detection completes successfully
- **THEN** the system MUST return a `DetectionOutput` with list of detected objects

### Requirement: Detection Events
The system SHALL publish `DetectionStarted` and `DetectionCompleted` events.

#### Scenario: Event publication
- **WHEN** detection starts or completes
- **THEN** the system MUST publish the corresponding event

### Requirement: Detection Exceptions
The system SHALL define `DetectionException` hierarchy for error handling.

#### Scenario: Exception handling
- **WHEN** detection fails
- **THEN** the system MUST throw a typed detection exception

### Requirement: Detection Repository Interface
The system SHALL provide an `IDetectionRepository` interface for persisting detection configuration.

#### Scenario: Configuration persistence
- **WHEN** detection configuration is saved
- **THEN** the system MUST use the repository interface to persist it

### Requirement: Detection Controller Interface
The system SHALL provide a `IDetectionController` interface for orchestrating detection operations.

#### Scenario: Controller orchestration
- **WHEN** a detection workflow is triggered
- **THEN** the controller MUST coordinate engine, repository, and event publishing
