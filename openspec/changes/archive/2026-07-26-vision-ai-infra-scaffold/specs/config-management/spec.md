## ADDED Requirements

### Requirement: Typed settings abstraction
The system SHALL provide a `VisionAISettings` class based on `pydantic_settings.BaseSettings` that loads configuration from environment variables and `.env` files.

#### Scenario: Settings load from environment
- **WHEN** the application starts
- **THEN** `VisionAISettings` SHALL be instantiable and read values from environment variables

#### Scenario: Settings validation
- **WHEN** a required setting is missing or has an invalid type
- **THEN** `VisionAISettings` SHALL raise a `ValidationError` at instantiation time

### Requirement: Settings groupings
The system SHALL organize settings into logical groups: `AppSettings`, `RedisSettings`, `MinIOSettings`, and `PipelineSettings`.

#### Scenario: Accessing grouped settings
- **WHEN** a consumer accesses `settings.redis.host`
- **THEN** the value SHALL correspond to the `VISION_REDIS_HOST` environment variable (or its default)

### Requirement: Settings factory protocol
The system SHALL define a `SettingsFactory` protocol that abstracts settings creation for testability.

#### Scenario: Custom factory injection
- **WHEN** a test provides a custom `SettingsFactory` implementation
- **THEN** the application SHALL use the custom factory's returned settings instance

### Requirement: Configuration documentation
The system SHALL provide a `config/README.md` that documents all available settings, their environment variable names, types, and default values.

#### Scenario: Developer reads config docs
- **WHEN** a developer opens `config/README.md`
- **THEN** they SHALL find a table of all settings with env var names, types, defaults, and descriptions
