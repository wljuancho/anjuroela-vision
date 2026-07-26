## ADDED Requirements

### Requirement: Detection repository interface
The system SHALL define a `DetectionRepository` protocol extending `Repository[Detection]` with additional methods: `find_by_frame_id`, `find_by_session_id`, and `find_by_label`.

#### Scenario: Find detections by frame
- **WHEN** `find_by_frame_id(frame_id)` is called
- **THEN** it SHALL return all Detection entities associated with that frame

#### Scenario: Find detections by session
- **WHEN** `find_by_session_id(session_id)` is called
- **THEN** it SHALL return all Detection entities within that session

### Requirement: TrackingObject repository interface
The system SHALL define a `TrackingObjectRepository` protocol extending `Repository[TrackingObject]` with additional methods: `find_by_session_id`, `find_active_by_session`, and `find_by_external_id`.

#### Scenario: Find active tracking objects
- **WHEN** `find_active_by_session(session_id)` is called
- **THEN** it SHALL return only TrackingObject entities with status `active`

### Requirement: Session repository interface
The system SHALL define a `SessionRepository` protocol extending `Repository[Session]` with additional methods: `find_by_status` and `find_recent`.

#### Scenario: Find sessions by status
- **WHEN** `find_by_status(status)` is called
- **THEN** it SHALL return all Session entities with the given status

### Requirement: Frame repository interface
The system SHALL define a `FrameRepository` protocol extending `Repository[Frame]` with additional methods: `find_by_session_id` and `find_by_sequence_range`.

#### Scenario: Find frames by session
- **WHEN** `find_by_session_id(session_id)` is called
- **THEN** it SHALL return all Frame entities for that session ordered by sequence number

### Requirement: Factory interfaces
The system SHALL define factory protocols: `FrameFactory` for creating Frame entities from raw data, `DetectionFactory` for creating Detection entities from inference output, and `SessionFactory` for creating Session entities with initial configuration.

#### Scenario: Frame factory creation
- **WHEN** `FrameFactory.create(session_id, sequence, data_ref)` is called
- **THEN** it SHALL return a new Frame entity with the provided attributes

#### Scenario: Detection factory creation
- **WHEN** `DetectionFactory.create(frame_id, label, confidence, bbox)` is called
- **THEN** it SHALL return a new Detection entity with the provided attributes

### Requirement: Policy interfaces
The system SHALL define policy protocols: `DetectionPolicy` for filtering and validating detections, and `TrackingPolicy` for determining tracking behavior (merge, split, lost).

#### Scenario: Detection policy evaluation
- **WHEN** `DetectionPolicy.is_satisfied(detection)` is called
- **THEN** it SHALL return True if the detection satisfies the policy rules

#### Scenario: Tracking policy evaluation
- **WHEN** `TrackingPolicy.should_merge(detection, tracking_object)` is called
- **THEN** it SHALL return True if the detection should be merged into the tracking object

### Requirement: Specification interfaces
The system SHALL define specification protocols: `DetectionSpecification` for filtering detections by criteria, `FrameSpecification` for filtering frames, and `SessionSpecification` for filtering sessions.

#### Scenario: Specification composition
- **WHEN** two specifications are combined with `&` (AND)
- **THEN** the resulting specification SHALL require both to be satisfied

#### Scenario: Specification negation
- **WHEN** a specification is negated with `~` (NOT)
- **THEN** the resulting specification SHALL return the inverse result

### Requirement: Domain event definitions
The system SHALL define concrete domain event dataclasses: `DetectionCreatedEvent`, `DetectionReviewedEvent`, `TrackingObjectCreatedEvent`, `TrackingObjectLostEvent`, `SessionCreatedEvent`, `SessionStartedEvent`, `SessionCompletedEvent`, and `SessionFailedEvent`.

#### Scenario: Event satisfies DomainEvent protocol
- **WHEN** a domain event dataclass is instantiated
- **THEN** it SHALL have `event_id`, `occurred_at`, and `event_type` attributes satisfying the DomainEvent protocol

### Requirement: Domain patterns documentation
The system SHALL provide a `app/core/domain/patterns/README.md` explaining factories, policies, specifications, and domain events with usage examples.

#### Scenario: Developer reads patterns docs
- **WHEN** a developer opens the patterns README
- **THEN** they SHALL find examples of each pattern and how they compose
