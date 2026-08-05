## ADDED Requirements

### Requirement: Application service interfaces
The system SHALL define application service protocols: `VideoIngestionService` for receiving and validating video inputs, `DetectionService` for orchestrating detection pipelines, and `TrackingService` for managing object tracking across frames.

#### Scenario: Video ingestion service contract
- **WHEN** `VideoIngestionService.ingest_video(source_url, config)` is called
- **THEN** it SHALL return `Result[Session, VisionAIError]` containing the created session

#### Scenario: Detection service contract
- **WHEN** `DetectionService.process_frame(frame)` is called
- **THEN** it SHALL return `Result[list[Detection], VisionAIError]` containing the detections

#### Scenario: Tracking service contract
- **WHEN** `TrackingService.process_detections(session_id, frame_id, detections)` is called
- **THEN** it SHALL return `Result[list[TrackingObject], VisionAIError]` containing updated tracking objects

### Requirement: Use case interfaces
The system SHALL define use case protocols: `AnalyzeVideoUseCase` for end-to-end video analysis, `GetSessionResultsUseCase` for retrieving session results, and `ManageSessionUseCase` for session lifecycle operations.

#### Scenario: Analyze video use case contract
- **WHEN** `AnalyzeVideoUseCase.execute(request)` is called
- **THEN** it SHALL return `Result[Session, VisionAIError]` and orchestrate ingestion, detection, and tracking

#### Scenario: Get session results use case contract
- **WHEN** `GetSessionResultsUseCase.execute(session_id)` is called
- **THEN** it SHALL return `Result[SessionResults, VisionAIError]` with all detections and tracking data

### Requirement: Pipeline context aggregate
The system SHALL provide a `PipelineContext` entity extending `AggregateRoot` with attributes: `session_id`, `current_frame_number`, `total_frames`, `status`, `detections_count`, `tracking_objects_count`, and `error_state`.

#### Scenario: Pipeline context creation
- **WHEN** a PipelineContext is created for a session
- **THEN** it SHALL have status `initialized` and zero counters

#### Scenario: Pipeline context progression
- **WHEN** `PipelineContext.record_frame_processed()` is called
- **THEN** it SHALL increment `current_frame_number` and update `updated_at`

#### Scenario: Pipeline context failure
- **WHEN** `PipelineContext.record_error(error_state)` is called
- **THEN** it SHALL set status to `failed` and store the error state

### Requirement: Pipeline stage protocol
The system SHALL define a `PipelineStage` protocol with `process(context: PipelineContext) -> Result[PipelineContext, VisionAIError]` method for composable pipeline steps.

#### Scenario: Pipeline stage contract
- **WHEN** a class implements the PipelineStage protocol
- **THEN** it SHALL be usable as a step in the pipeline orchestration

### Requirement: Request/Response DTOs for application layer
The system SHALL define `AnalyzeVideoRequest`, `SessionResults`, `SessionStatusResponse` DTOs using Pydantic BaseModel for application layer communication.

#### Scenario: Analyze video request
- **WHEN** an AnalyzeVideoRequest is created
- **THEN** it SHALL contain `video_url`, `config` (optional), and `request_id`

#### Scenario: Session results
- **WHEN** a SessionResults is created
- **THEN** it SHALL contain `session_id`, `detections`, `tracking_objects`, and `status`

### Requirement: Application layer documentation
The system SHALL provide a `app/application/README.md` explaining service interfaces, use cases, pipeline context, and the application layer architecture.

#### Scenario: Developer reads application docs
- **WHEN** a developer opens the application README
- **THEN** they SHALL find the dependency flow from use cases to services to domain, with code examples
