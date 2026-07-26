## ADDED Requirements

### Requirement: Frame entity
The system SHALL provide a `Frame` entity extending `BaseEntity` representing a single video frame with attributes: `session_id`, `sequence_number`, `timestamp`, `width`, `height`, `pixel_format`, and `data_reference`.

#### Scenario: Frame creation
- **WHEN** a Frame is instantiated
- **THEN** it SHALL have a generated UUID `id`, a `session_id`, a `sequence_number`, and resolution attributes

#### Scenario: Frame equality
- **WHEN** two Frame entities have the same `id`
- **THEN** they SHALL be considered equal regardless of other attributes

### Requirement: BoundingBox value object
The system SHALL provide a `BoundingBox` value object with attributes: `x_min`, `y_min`, `x_max`, `y_max`, all as `float` representing normalized coordinates (0.0 to 1.0).

#### Scenario: BoundingBox creation
- **WHEN** a BoundingBox is created with coordinates
- **THEN** it SHALL store normalized coordinates and provide `width` and `height` computed properties

#### Scenario: BoundingBox equality
- **WHEN** two BoundingBox instances have identical coordinates
- **THEN** they SHALL be considered equal

### Requirement: Detection entity
The system SHALL provide a `Detection` entity extending `AggregateRoot` with attributes: `frame_id`, `label`, `confidence`, `bounding_box`, `model_version`, and `metadata`.

#### Scenario: Detection creation
- **WHEN** a Detection is instantiated
- **THEN** it SHALL have a generated UUID `id`, a `frame_id`, and a `confidence` score

#### Scenario: Detection domain event
- **WHEN** a Detection is marked as reviewed via `mark_reviewed()`
- **THEN** it SHALL raise a `DetectionReviewedEvent`

### Requirement: TrackingObject entity
The system SHALL provide a `TrackingObject` entity extending `AggregateRoot` with attributes: `session_id`, `external_id`, `label`, `first_seen_frame_id`, `last_seen_frame_id`, `status`, and `trajectory`.

#### Scenario: TrackingObject creation
- **WHEN** a TrackingObject is instantiated
- **THEN** it SHALL have a generated UUID `id`, a `session_id`, and an `external_id` from the tracking system

#### Scenario: TrackingObject lifecycle
- **WHEN** a TrackingObject transitions to `lost` status
- **THEN** it SHALL raise a `TrackingObjectLostEvent`

### Requirement: InferenceResult value object
The system SHALL provide an `InferenceResult` value object with attributes: `model_name`, `model_version`, `detections`, `processing_time_ms`, and `raw_output_reference`.

#### Scenario: InferenceResult creation
- **WHEN** an InferenceResult is created
- **THEN** it SHALL contain a list of Detection references and timing information

### Requirement: VideoMetadata value object
The system SHALL provide a `VideoMetadata` value object with attributes: `source_url`, `duration_seconds`, `fps`, `resolution`, `codec`, and `file_size_bytes`.

#### Scenario: VideoMetadata creation
- **WHEN** VideoMetadata is created for a video
- **THEN** it SHALL contain all metadata fields describing the video source

### Requirement: Session aggregate
The system SHALL provide a `Session` entity extending `AggregateRoot` with attributes: `video_metadata`, `status`, `config`, `started_at`, `completed_at`, and `error_message`.

#### Scenario: Session creation
- **WHEN** a Session is created
- **THEN** it SHALL have status `pending`, a `started_at` timestamp, and contain VideoMetadata

#### Scenario: Session lifecycle events
- **WHEN** a Session transitions to `processing` status
- **THEN** it SHALL raise a `SessionStartedEvent`

#### Scenario: Session completion
- **WHEN** a Session transitions to `completed` status
- **THEN** it SHALL raise a `SessionCompletedEvent` and set `completed_at`

### Requirement: Vision domain entities documentation
The system SHALL provide a `app/core/domain/README.md` explaining all entities, value objects, their relationships, and usage patterns.

#### Scenario: Developer reads domain docs
- **WHEN** a developer opens the domain README
- **THEN** they SHALL find a table of all entities and value objects with their attributes and relationships
