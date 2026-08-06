# Architecture

Angel Vision AI Service — architectural overview and design principles.

## Hexagonal Architecture

The service follows hexagonal (ports and adapters) architecture. The domain core
is isolated from infrastructure concerns via protocol-based interfaces (ports).

```
services/vision-ai/
├── app/
│   ├── core/          # Domain Kernel (innermost ring)
│   │   ├── entities.py     # BaseEntity, BaseValueObject, AggregateRoot
│   │   └── interfaces.py   # DomainEvent, Repository[T], UnitOfWork
│   ├── runtime/       # AI engine infrastructure runtime
│   │   ├── container.py     # Dependency injection container
│   │   ├── engine_registry.py # Engine registry (type + id resolution)
│   │   ├── event_bus.py     # In-process pub/sub event bus
│   │   ├── command_bus.py   # In-process command dispatch bus
│   │   ├── lifecycle.py     # Engine initialize/start/stop coordinator
│   │   └── exceptions.py    # Typed infrastructure errors
│   ├── pipelines/     # Pipeline orchestration runtime
│   │   ├── context.py       # PipelineStep protocol, PipelineContext
│   │   ├── builder.py       # PipelineBuilder -> PipelineDefinition
│   │   ├── registry.py      # Named pipeline registration/resolution
│   │   ├── manager.py       # Sequential execution, cancellation, status
│   │   └── exceptions.py    # Typed pipeline errors
│   ├── api/           # Inbound Adapters (HTTP layer)
│   │   ├── interfaces.py   # MiddlewareFactory, DependencyProvider
│   │   ├── router_factory.py
│   │   └── schemas.py      # Request/Response schemas
│   ├── models/        # (reserved for future AI models)
│   ├── services/      # (reserved for future domain services)
│   └── main.py        # Application entry point (untouched)
├── config/            # Configuration (outer ring)
│   ├── interfaces.py  # SettingsFactory protocol
│   └── settings.py    # VisionAISettings with grouped config
├── shared/            # Shared Kernel (cross-cutting)
│   ├── dto.py         # RequestDTO, ResponseDTO, ErrorDTO
│   ├── exceptions.py  # VisionAIError hierarchy
│   ├── ports.py       # Port protocols: Storage, MessageBroker, Cache,
│   │                  #   ComputeRuntime, Vision, Logging, Telemetry,
│   │                  #   Metrics, HealthCheck
│   └── result.py      # Result[T, E] monad
├── tests/             # Test Infrastructure
│   ├── client.py      # create_test_client
│   ├── fixtures/      # pytest fixtures
│   └── mocks/         # MockFactory for ports
├── training/          # (reserved for future training scripts)
└── requirements.txt   # Dependencies (untouched)
```

## Dependency Direction

Dependencies flow **inward only**. Outer layers may depend on inner layers.
Inner layers must never import from outer layers.

```
┌──────────────────────────────────────────────┐
│              config/                          │
│         (Settings abstraction)                │
├──────────────────────────────────────────────┤
│              shared/                          │
│     (DTOs, Result, Exceptions, Ports)         │
├──────────────────────────────────────────────┤
│           app/core/   ◄────────────────────── │── Domain Kernel
│      (Entities, Value Objects, Events)        │     (innermost)
├──────────────────────────────────────────────┤
│              app/api/                         │
│     (FastAPI routers, schemas, middleware)     │
├──────────────────────────────────────────────┤
│           app/main.py                         │
│         (Application entry point)             │
└──────────────────────────────────────────────┘
```

| Layer | Depends On | Contains |
|-------|-----------|----------|
| `app/core/` | Nothing | Entities, VOs, domain events, repository protocols |
| `shared/` | Nothing | DTOs, Result, exceptions, port protocols |
| `config/` | Nothing | Settings classes, factory protocol |
| `app/runtime/` | `core/`, `shared/` | DI container, engine registry, event/command buses, lifecycle coordinator |
| `app/pipelines/` | `app/runtime/`, `core/`, `shared/` | Step protocol, context, builder, registry, manager |
| `app/api/` | `core/`, `shared/` | Routers, schemas, middleware, DI |
| `tests/` | All (for testing) | Fixtures, mocks, test client |

## Runtime and Pipeline Orchestration

The AI engine infrastructure is a protocol-driven runtime that connects the
engines without coupling them to each other or to concrete backends.

- **`app/runtime/`** wires engines and services through abstractions:
  `Container` (lazy singleton DI, factories receive the container),
  `EngineRegistry` (register by engine type + unique id, resolve by type or
  id, validated against the known engine contract set), `EventBus` (async
  pub/sub with handler isolation and observability records), `CommandBus`
  (single-handler dispatch with typed not-found errors and records), and
  `LifecycleCoordinator` (initialize/start/stop across all engines,
  aggregating per-engine failures and stopping in reverse start order).
- **`app/pipelines/`** orchestrates engine steps declaratively:
  `PipelineStep` protocol (name + `async run(ctx)`), `PipelineContext`
  (correlation id, shared key/value state, cancellation), `PipelineBuilder`
  (ordered, validated definitions), `PipelineRegistry` (register/resolve by
  name), and `PipelineManager` (sequential execution on a fresh context,
  abort on first step failure, `stop()` cancellation, idle/running status).
- **Integration ports** in `shared/ports.py` are interface-only contracts for
  future backends (`ComputeRuntimePort`, `VisionPort`, `LoggingPort`,
  `TelemetryPort`, `MetricsPort`, `HealthCheckPort`, plus the existing
  `StoragePort`, `MessageBrokerPort`, `CachePort`). No concrete backend
  library is imported by the ports; adapters will be the only place that maps
  them to a backend.

## Design Principles

### Clean Architecture

- **Entities** (`app/core/entities.py`): Business objects with identity
- **Use Cases** (future): Orchestrate entity behavior
- **Interface Adapters** (`app/api/`): Convert between layers
- **Frameworks** (`main.py`): FastAPI as the delivery mechanism

### Domain-Driven Design

- **Aggregates**: `AggregateRoot` as consistency boundaries
- **Value Objects**: `BaseValueObject` for immutable concepts
- **Domain Events**: `DomainEvent` protocol for inter-aggregate communication
- **Repositories**: `Repository[T]` protocol for persistence contracts

### SOLID Principles

- **Single Responsibility**: Each module has one reason to change
- **Open/Closed**: Protocol-based extension without modification
- **Liskov Substitution**: Any protocol implementation is interchangeable
- **Interface Segregation**: Small, focused protocols (ports)
- **Dependency Inversion**: Depend on abstractions, not concretions

### Result Monad

Domain operations that can fail return `Result[T, E]` instead of raising exceptions:

```python
from shared.result import Result, Ok, Error

def validate_video(url: str) -> Result[bool, ValidationError]:
    if not url.startswith("http"):
        return Error(ValidationError("Invalid URL"))
    return Ok(True)
```

- **Expected failures** → `Result` (validation, not-found, conflict)
- **Unexpected failures** → Exceptions (connection, I/O, system)

## Adding New Modules

1. Create a directory under the appropriate layer
2. Add `__init__.py` (empty or with re-exports)
3. Define interfaces in `interfaces.py` (protocols)
4. Implement adapters in separate files
5. Update this ARCHITECTURE.md with the new module

## Testing

Tests live in `tests/` and use the provided infrastructure:

```python
from tests.client import create_test_client
from tests.mocks import MockFactory

def test_analyze_endpoint():
    storage = MockFactory.create_storage_mock()
    client = create_test_client(app, dependency_overrides={StoragePort: storage})
    response = client.post("/api/v1/analyze", json={"video_url": "http://..."})
    assert response.status_code == 200
```
