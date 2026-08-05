## Context

The vision-ai microservice has base infrastructure from the previous change: `BaseEntity`, `BaseValueObject`, `AggregateRoot`, `Repository[T]`, `UnitOfWork`, `DomainEvent`, `Result[T,E]`, and a structured exception hierarchy. However, these are generic abstractions with no vision-domain semantics.

We now need the **ubiquitous language** of the vision domain — the entities, value objects, and patterns that express what the service actually processes: video frames, object detections, tracking identities, inference results, and session management. Without these contracts, application services and use cases have no domain vocabulary to operate against.

**Current state:**
- `app/core/entities.py`: BaseEntity, BaseValueObject, AggregateRoot
- `app/core/interfaces.py`: DomainEvent, Repository[T], UnitOfWork
- `shared/result.py`: Result[T, E]
- `shared/exceptions.py`: VisionAIError hierarchy

**Constraints:**
- Cannot modify existing files
- No external libraries beyond Python stdlib
- No behavior implementation — only contracts and base classes
- Must inherit from existing base classes where appropriate

## Goals / Non-Goals

**Goals:**
- Define all vision-domain entities as dataclasses inheriting from BaseEntity/AggregateRoot
- Define all vision-domain value objects inheriting from BaseValueObject
- Define repository interfaces for each aggregate using the existing Repository[T] protocol
- Define factory, policy, and specification interfaces
- Define domain events for detection, tracking, and session lifecycle
- Define application service and use case interfaces
- Define pipeline context and orchestration contracts
- Provide comprehensive README documentation for each module

**Non-Goals:**
- Implementing any AI/ML logic (detection, tracking, OCR)
- Implementing repository concrete classes
- Implementing use case logic
- Adding new dependencies
- Database schema or migrations
- API endpoint implementation

## Decisions

### 1. Separate domain entities from value objects by file

**Decision:** Place entities in `app/core/entities/vision.py` and value objects in `app/core/entities/value_objects.py` (or equivalent split).

**Rationale:** Entities have identity and lifecycle; value objects are immutable and defined by attributes. Separating them makes the distinction explicit and prevents accidental coupling. However, since `app/core/entities.py` already exists as a single file, the new vision-specific entities will go in a new `app/core/domain/` subdirectory to avoid modifying the existing file.

**Alternative considered:** Putting everything in one file — rejected because it would create a monolithic file as the domain grows.

### 2. Domain events as concrete dataclasses

**Decision:** Define domain events as `@dataclass` classes that satisfy the `DomainEvent` protocol, not as Protocol subclasses.

**Rationale:** Events are data carriers. Using dataclasses gives us free `__init__`, `__eq__`, and `__repr__`. They satisfy the DomainEvent protocol structurally (duck typing) without needing to inherit from it.

### 3. Pipeline context as a separate aggregate

**Decision:** `PipelineContext` is an AggregateRoot that tracks the state of a processing pipeline for a video/session.

**Rationale:** Pipeline context has identity (pipeline execution ID), lifecycle (created → processing → completed/failed), and mutates over time. It's the orchestration boundary that ties frames, detections, and tracking together.

### 4. Specifications as Protocol-based composable predicates

**Decision:** Specifications are Protocol classes with a `is_satisfied_by(candidate: T) -> bool` method.

**Rationale:** Follows the Specification pattern from DDD. Protocol-based allows composable specifications without inheritance. Can be combined with `&` (AND), `|` (OR), `~` (NOT) operators in concrete implementations.

### 5. No `__init__.py` re-exports

**Decision:** All `__init__.py` files are empty. Explicit imports from specific modules.

**Rationale:** Prevents circular imports, keeps module boundaries clean, and makes dependencies explicit.

## Risks / Trade-offs

- **[Over-abstraction for no behavior]** → Mitigated by keeping each file focused on one concept. The contracts are small and clear. Behavior comes later.
- **[Domain events without dispatch]** → Events are collected but not dispatched. This is intentional — dispatch is an infrastructure concern added later.
- **[Specifications without implementations]** → Specification protocols define the contract. Concrete implementations will be added when business rules are implemented.
