## ADDED Requirements

### Requirement: Base test fixture module
The system SHALL provide a `tests/fixtures/` package with reusable pytest fixtures for settings, mock repositories, and test clients.

#### Scenario: Settings fixture
- **WHEN** a test requests the `test_settings` fixture
- **THEN** it SHALL return a `VisionAISettings` instance with test-appropriate defaults

#### Scenario: Mock repository fixture
- **WHEN** a test requests the `mock_repository` fixture
- **THEN** it SHALL return a mock implementing the `Repository` protocol

### Requirement: Mock factory base
The system SHALL provide a `MockFactory` base class with methods to create pre-configured mock objects for common ports (storage, cache, broker).

#### Scenario: Storage mock creation
- **WHEN** `MockFactory.create_storage_mock()` is called
- **THEN** it SHALL return a mock implementing `StoragePort` with sensible default return values

#### Scenario: Cache mock creation
- **WHEN** `MockFactory.create_cache_mock()` is called
- **THEN** it SHALL return a mock implementing `CachePort` with in-memory storage behavior

### Requirement: Test client factory
The system SHALL provide a `create_test_client` function that returns a `TestClient` configured with the test application settings and dependency overrides.

#### Scenario: Test client creation
- **WHEN** `create_test_client(app)` is called
- **THEN** it SHALL return a Starlette `TestClient` bound to the provided FastAPI app

### Requirement: Test documentation
The system SHALL provide a `tests/README.md` explaining available fixtures, mock factories, and testing patterns.

#### Scenario: Developer reads test docs
- **WHEN** a developer opens `tests/README.md`
- **THEN** they SHALL find examples of using fixtures, creating mocks, and writing integration tests
