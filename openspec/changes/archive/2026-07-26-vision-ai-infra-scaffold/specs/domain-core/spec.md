## ADDED Requirements

### Requirement: Base entity class
The system SHALL provide a `BaseEntity` class with `id` (UUID), `created_at`, and `updated_at` fields.

#### Scenario: Entity creation
- **WHEN** a new entity is instantiated
- **THEN** it SHALL have a generated UUID `id`, a `created_at` timestamp, and an `updated_at` timestamp set to the current time

#### Scenario: Entity equality
- **WHEN** two entities have the same `id`
- **THEN** they SHALL be considered equal regardless of other field values

### Requirement: Base value object class
The system SHALL provide a `BaseValueObject` class that implements equality by value (all fields).

#### Scenario: Value object equality
- **WHEN** two value objects have identical field values
- **THEN** they SHALL be considered equal

#### Scenario: Value object inequality
- **WHEN** two value objects differ in any field
- **THEN** they SHALL be considered unequal

### Requirement: Aggregate root base
The system SHALL provide an `AggregateRoot` class extending `BaseEntity` with a list of domain events.

#### Scenario: Raising domain events
- **WHEN** an aggregate calls `self.raise_event(event)`
- **THEN** the event SHALL be appended to its internal events list

#### Scenario: Collecting domain events
- **WHEN** `aggregate.collect_events()` is called
- **THEN** it SHALL return all pending events and clear the internal list

### Requirement: Domain event base
The system SHALL define a `DomainEvent` protocol with `event_id`, `occurred_at`, and `event_type` attributes.

#### Scenario: Event creation
- **WHEN** a class implements the `DomainEvent` protocol
- **THEN** it SHALL be usable as a domain event in aggregate root event collection

### Requirement: Repository interface
The system SHALL define a generic `Repository[T]` protocol with `find_by_id`, `save`, `delete`, and `find_all` methods.

#### Scenario: Repository contract adherence
- **WHEN** a concrete repository implements `Repository[T]`
- **THEN** it SHALL satisfy all method signatures defined in the protocol

### Requirement: Unit of work protocol
The system SHALL define a `UnitOfWork` protocol with `commit`, `rollback`, and `__aenter__`/`__aexit__` methods.

#### Scenario: Transactional boundary
- **WHEN** a use case operates within a `UnitOfWork` context manager
- **THEN** changes SHALL be committed on successful exit and rolled back on exception

### Requirement: Domain documentation
The system SHALL provide a `app/core/README.md` explaining the domain kernel structure, entity hierarchy, and usage patterns.

#### Scenario: Developer reads domain docs
- **WHEN** a developer opens `app/core/README.md`
- **THEN** they SHALL find explanations of BaseEntity, ValueObject, AggregateRoot, DomainEvent, Repository, and UnitOfWork with usage examples
