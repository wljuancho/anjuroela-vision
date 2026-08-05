## Why

The vision-ai microservice has base infrastructure (entities, DTOs, ports) but lacks the domain-specific contracts that define what the service actually *does*. Without domain entities like `Frame`, `Detection`, `TrackingObject`, and their associated factories, policies, and specifications, the application layer has no vocabulary to express business logic. We need these contracts now so that use cases, application services, and pipeline orchestrators can be built against stable interfaces before any AI implementation begins.

## What Changes

- Create vision-AI domain entities: `Frame`, `BoundingBox`, `Detection`, `TrackingObject`, `InferenceResult`, `VideoMetadata`, `Session`
- Create value objects: `PixelFormat`, `Resolution`, `Timestamp`, `ConfidenceScore`, `Coordinates`
- Create repository interfaces for each aggregate
- Create factory interfaces for complex entity construction
- Create policy interfaces for detection rules and tracking behavior
- Create specification interfaces for querying and filtering domain objects
- Create domain event definitions for detection, tracking, and session lifecycle
- Create application service interfaces and use case contracts
- Create pipeline context and orchestration contracts
- **No behavior implemented** — only contracts, base classes, and interfaces

## Capabilities

### New Capabilities

- `vision-domain-entities`: Core domain entities and value objects for computer vision (Frame, BoundingBox, Detection, TrackingObject, InferenceResult, VideoMetadata, Session)
- `vision-domain-patterns`: Domain patterns — factories, policies, specifications, and domain events for the vision domain
- `vision-application-layer`: Application service interfaces, use case contracts, and pipeline orchestration abstractions

### Modified Capabilities

<!-- No existing specs to modify -->

## Impact

- **Code**: New files under `app/core/` (entities, interfaces, events, factories, policies, specifications) and new `app/application/` module (services, use cases, pipeline)
- **Dependencies**: No new packages; all contracts use only Python stdlib and existing base classes from `app/core/entities.py` and `shared/result.py`
- **Existing Files**: `app/core/entities.py` and `app/core/interfaces.py` remain untouched — new entities inherit from existing base classes
- **Architecture**: Establishes the ubiquitous language for the vision domain; all future AI pipelines, API endpoints, and infrastructure adapters will depend on these contracts
