## ADDED Requirements

### Requirement: Base router factory
The system SHALL provide a `create_router` function that returns a FastAPI `APIRouter` with standardized prefix, tags, and dependency injection setup.

#### Scenario: Router creation with prefix
- **WHEN** `create_router(prefix="/api/v1/analyze", tags=["analysis"])` is called
- **THEN** it SHALL return an `APIRouter` with the specified prefix and tags

### Requirement: Request/response schema base classes
The system SHALL provide `BaseRequestSchema` and `BaseResponseSchema` Pydantic models with common fields (`request_id`, `timestamp`, `status`).

#### Schema: Standard request envelope
- **WHEN** an API endpoint accepts a request
- **THEN** the request schema SHALL include a `request_id` (UUID) field

#### Scenario: Standard response envelope
- **WHEN** an API endpoint returns a response
- **THEN** the response schema SHALL include `status` (success/error) and `timestamp` fields

### Requirement: Error response schema
The system SHALL define an `ErrorResponseSchema` with `error_code`, `message`, `details`, and `request_id` fields.

#### Scenario: Error response format
- **WHEN** an endpoint returns an error
- **THEN** the response SHALL conform to `ErrorResponseSchema` with a non-null `error_code` and `message`

### Requirement: Middleware interface
The system SHALL define a `MiddlewareFactory` protocol that creates FastAPI middleware callables.

#### Scenario: Custom middleware injection
- **WHEN** a middleware factory is registered with the application
- **THEN** it SHALL be callable and return a middleware function compatible with ASGI

### Requirement: Dependency injection protocol
The system SHALL define a `DependencyProvider` protocol for registering and resolving dependencies.

#### Scenario: Provider registration
- **WHEN** a dependency provider is registered for a type `T`
- **THEN** `resolve(T)` SHALL return an instance of `T` (or a registered implementation)

### Requirement: API documentation
The system SHALL provide an `app/api/README.md` explaining router creation, schema conventions, middleware registration, and dependency injection patterns.

#### Scenario: Developer reads API docs
- **WHEN** a developer opens `app/api/README.md`
- **THEN** they SHALL find examples of creating routers, defining schemas, and registering middleware
