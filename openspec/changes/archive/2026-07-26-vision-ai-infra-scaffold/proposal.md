## Why

The `services/vision-ai` microservice currently consists of a bare FastAPI scaffold with empty placeholder directories and no architectural foundation. Without a proper infrastructure layer, adding AI pipelines, domain logic, or API endpoints will result in tightly coupled, untestable code. We need to establish the base infrastructure now—before any business logic is implemented—to enforce Clean Architecture boundaries, enable dependency injection, and ensure the service can scale with maintainability as computer vision capabilities are added incrementally.

## What Changes

- Create `config/` module with settings abstraction and environment-based configuration contracts
- Create `core/` module with domain base entities, value objects, and shared kernel interfaces
- Create `shared/` module with cross-cutting concerns: DTOs, exceptions, result types, and port definitions
- Create `api/` module with FastAPI router base classes, request/response schemas, and middleware contracts
- Create `tests/` module with base test fixtures, mocks, and test utilities
- Establish port/adapter boundaries (hexagonal) via interface definitions in each module
- Define base classes for use cases, repositories, and services following DDD patterns
- **No business logic, AI models, or algorithms are implemented**—only structural contracts

## Capabilities

### New Capabilities

- `config-management`: Environment-aware configuration abstraction with typed settings and validation contracts
- `domain-core`: Domain kernel with base entities, value objects, aggregates, domain events, and repository interfaces
- `shared-kernel`: Cross-cutting DTOs, result monads, exception hierarchy, and port definitions shared across modules
- `api-scaffold`: FastAPI router base, request/response contract classes, middleware interfaces, and error handling hooks
- `test-infrastructure`: Base test fixtures, mock factories, and testing utilities for the vision-ai service

### Modified Capabilities

<!-- No existing specs to modify -->

## Impact

- **Code**: New directories under `services/vision-ai/` (`config/`, `shared/`, `tests/`);扩展 `app/core/` and `app/api/` with interface files
- **Dependencies**: No new packages added; all interfaces use only Python stdlib and existing FastAPI
- **Existing Files**: `app/main.py` and `requirements.txt` remain untouched per constraints
- **Systems**: Establishes the contract layer that future AI pipeline modules, domain services, and API endpoints will depend on
