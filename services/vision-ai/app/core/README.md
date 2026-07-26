# Domain Core

The domain kernel of the Vision AI service. Contains base classes and interfaces
for domain-driven design patterns.

## Structure

```
app/core/
├── __init__.py
├── entities.py     # BaseEntity, BaseValueObject, AggregateRoot
├── interfaces.py   # DomainEvent, Repository[T], UnitOfWork protocols
└── README.md
```

## Architecture

This module sits at the center of the hexagonal architecture. It has **no dependencies**
on infrastructure, APIs, or external services. All outer layers depend on these abstractions.

```
        ┌─────────────────────────────┐
        │       config/               │
        │   (Settings abstraction)    │
        ├─────────────────────────────┤
        │       shared/               │
        │   (DTOs, Result, Ports)     │
        ├─────────────────────────────┤
        │       app/core/   ◄─────────│── Domain Kernel (this module)
        │   (Entities, VO, Events)    │
        ├─────────────────────────────┤
        │       app/api/              │
        │   (FastAPI routers)         │
        └─────────────────────────────┘
```

**Dependency rule:** Outer layers may depend on inner layers. Inner layers must never
depend on outer layers.

## Base Classes

### BaseEntity

Root class for all entities with identity. Equality is based on `id`.

```python
from app.core.entities import BaseEntity

class Analysis(BaseEntity):
    video_url: str
    status: str

a1 = Analysis(id="123", video_url="http://...", status="pending")
a2 = Analysis(id="123", video_url="http://...", status="completed")
assert a1 == a2  # Same id → equal
```

### BaseValueObject

Root class for immutable value objects. Equality is based on all fields.

```python
from app.core.entities import BaseValueObject

class Coordinates(BaseValueObject):
    x: float
    y: float

c1 = Coordinates(x=1.0, y=2.0)
c2 = Coordinates(x=1.0, y=2.0)
assert c1 == c2  # Same values → equal
```

### AggregateRoot

Base for aggregate roots with domain event collection.

```python
from app.core.entities import AggregateRoot

class Detection(AggregateRoot):
    label: str
    confidence: float

    def mark_reviewed(self) -> None:
        self.status = "reviewed"
        self.raise_event(DetectionReviewedEvent(detection_id=self.id))
```

## Protocols

### DomainEvent

Protocol for domain events with `event_id`, `occurred_at`, and `event_type`.

### Repository[T]

Generic protocol for persistence. Implementations provide the storage mechanism:

```python
from app.core.interfaces import Repository

class PostgresDetectionRepository:
    async def find_by_id(self, entity_id: str) -> Optional[Detection]: ...
    async def find_all(self) -> list[Detection]: ...
    async def save(self, entity: Detection) -> Detection: ...
    async def delete(self, entity_id: str) -> bool: ...
```

### UnitOfWork

Protocol for transactional boundaries. Ensures atomicity across repositories:

```python
from app.core.interfaces import UnitOfWork

async def approve_detection(uow: UnitOfWork, detection_id: str):
    async with uow:
        detection = await detection_repo.find_by_id(detection_id)
        detection.mark_reviewed()
        await detection_repo.save(detection)
        # auto-commits on clean exit
```

## Extending

When creating domain entities:
1. Inherit from `BaseEntity` or `AggregateRoot` for entities with identity
2. Inherit from `BaseValueObject` for immutable values
3. Define `Repository[YourEntity]` protocols for persistence contracts
4. Use `DomainEvent` protocol for event classes

## Related Modules

- **[config/](../../../config/README.md)** — Environment-aware settings (VisionAISettings)
- **[shared/](../../../shared/README.md)** — DTOs, Result monad, exception hierarchy, port protocols
- **[app/api/](../api/README.md)** — FastAPI routers, request/response schemas, middleware
- **[tests/](../../../tests/README.md)** — Test fixtures, mock factories, testing utilities
