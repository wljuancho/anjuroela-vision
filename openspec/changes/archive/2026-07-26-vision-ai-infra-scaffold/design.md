## Context

The `services/vision-ai` microservice is a FastAPI-based Python service destined to host computer vision pipelines (object detection, OCR, re-identification, SLAM). Currently it contains only a bare `main.py` with placeholder directories. No architectural patterns are enforced, no interfaces exist, and no dependency boundaries are defined.

The service must eventually integrate with the broader Angel Vision platform (NestJS backend, PostgreSQL/Prisma, Redis, MinIO) while remaining independently deployable. AI dependencies (OpenCV, YOLO, Torch, PaddleOCR) are declared in `requirements.txt` but must not be imported at the infrastructure layer.

**Constraints:**
- Cannot modify `main.py`, `requirements.txt`, or existing files
- Cannot install new packages
- Must follow Clean Architecture, DDD, SOLID, Hexagonal Architecture, DI
- Only structural contracts—no business logic or AI algorithms

## Goals / Non-Goals

**Goals:**
- Establish a layered architecture with explicit dependency directions (outer → inner)
- Define Python `Protocol`-based interfaces (ports) for all major extension points
- Create base classes for domain entities, use cases, repositories, and DTOs
- Provide a typed configuration abstraction using Pydantic `BaseSettings` (already available via FastAPI)
- Define a structured exception hierarchy with a base `VisionAIError`
- Create test infrastructure with base fixtures and mock factories
- Each module self-contained with its own README, interfaces, contracts, and documentation

**Non-Goals:**
- Implementing any AI/ML pipeline logic
- Creating concrete repository or service implementations
- Adding new Python dependencies
- Modifying existing FastAPI routes or `main.py`
- Database migrations or ORM setup
- Authentication/authorization logic
- Performance optimization or caching strategies

## Decisions

### 1. Protocol-based interfaces over ABC

**Decision:** Use `typing.Protocol` for all port definitions instead of `abc.ABC`.

**Rationale:** Python's structural subtyping (duck typing with type safety) allows any class to satisfy a protocol without inheritance. This is more Pythonic, enables mocking without subclassing, and decouples consumers from provider hierarchies. ABCs force inheritance which creates tighter coupling.

**Alternative considered:** ABC with `@abstractmethod` — rejected because it forces MRO complications and makes mocking harder.

### 2. Flat module structure under `services/vision-ai/`

**Decision:** Place `config/`, `shared/`, `tests/` as sibling directories to `app/`, and keep `core/` and `api/` inside `app/`.

**Rationale:** The existing structure has `app/core/` and `app/api/` already. `config/`, `shared/`, and `tests/` are infrastructure concerns that sit outside the application boundary. This mirrors hexagonal architecture where the application core is surrounded by infrastructure.

```
services/vision-ai/
├── app/
│   ├── core/          # Domain kernel (entities, value objects, events)
│   ├── api/           # Inbound adapters (FastAPI routers, schemas)
│   ├── main.py        # Entry point (untouched)
│   └── ...existing/
├── config/            # Settings abstraction
├── shared/            # Cross-cutting: DTOs, exceptions, ports
├── tests/             # Test infrastructure
└── requirements.txt   # (untouched)
```

### 3. Pydantic BaseSettings for configuration

**Decision:** Use `pydantic_settings.BaseSettings` (available via FastAPI's pydantic dependency) for typed configuration.

**Rationale:** Already available as a transitive dependency. Provides validation, env-var binding, `.env` file support, and type safety. No new package needed.

**Alternative considered:** Plain dataclasses — rejected because they lack validation and env-var integration.

### 4. Result monad pattern for error handling

**Decision:** Introduce a `Result[T, E]` type in `shared/` instead of raising exceptions for expected failures.

**Rationale:** Explicit success/failure handling forces callers to handle errors. Domain operations that can fail (validation, not-found) return `Result` while infrastructure errors (connection, I/O) raise exceptions. This separates expected from unexpected failures.

### 5. No `__init__.py` files with logic

**Decision:** All `__init__.py` files are empty or contain only re-exports for convenience. No business logic in init files.

**Rationale:** Keeps imports explicit, avoids circular dependencies, and maintains clean module boundaries. Each module's public API is defined by its `interfaces.py` or `contracts.py` file.

## Risks / Trade-offs

- **[Over-engineering for current scope]** → Mitigated by keeping each module minimal (only interfaces + base classes). The structure scales down as easily as it scales up.
- **[Protocol vs ABC compatibility]** → Python 3.8+ required for Protocol; FastAPI already requires 3.8+, so this is safe.
- **[Result monad adds cognitive load]** → Mitigated by clear documentation in `shared/README.md` and consistent usage patterns in specs.
- **[Empty modules may confuse contributors]** → Mitigated by comprehensive README.md files in each module explaining purpose, contents, and usage patterns.
