# API Scaffold

FastAPI router base, request/response schemas, and middleware contracts.

## Structure

```
app/api/
├── __init__.py
├── interfaces.py      # MiddlewareFactory, DependencyProvider protocols
├── router_factory.py  # create_router function
├── schemas.py         # BaseRequestSchema, BaseResponseSchema, ErrorResponseSchema
└── README.md
```

## Router Creation

Use `create_router` to create standardized routers:

```python
from app.api.router_factory import create_router

router = create_router(
    prefix="/api/v1/analyze",
    tags=["analysis"],
)

@router.post("/")
async def analyze_video(request: AnalyzeRequest):
    return AnalyzeResponse(results={})
```

## Request/Response Schemas

### Base Classes

| Schema | Purpose | Key Fields |
|--------|---------|------------|
| `BaseRequestSchema` | Incoming requests | `request_id` (UUID) |
| `BaseResponseSchema` | Successful responses | `status`, `timestamp` |
| `ErrorResponseSchema` | Error responses | `error_code`, `message`, `details`, `request_id` |

### Extending Schemas

```python
from app.api.schemas import BaseRequestSchema, BaseResponseSchema

class AnalyzeRequest(BaseRequestSchema):
    video_url: str
    model: str = "default"
    confidence_threshold: float = 0.5

class AnalyzeResponse(BaseResponseSchema):
    detection_count: int
    processing_time_ms: float
    results: dict
```

## Middleware

Implement the `MiddlewareFactory` protocol to create middleware:

```python
from app.api.interfaces import MiddlewareFactory

class LoggingMiddlewareFactory:
    def create(self):
        async def middleware(request, call_next):
            print(f"Request: {request.method} {request.url}")
            response = await call_next(request)
            print(f"Response: {response.status_code}")
            return response
        return middleware

# Register with FastAPI app
app.add_middleware(LoggingMiddlewareFactory().create())
```

## Dependency Injection

Use the `DependencyProvider` protocol for DI:

```python
from app.api.interfaces import DependencyProvider

class SimpleDependencyProvider:
    def __init__(self):
        self._registry: dict[type, Any] = {}

    def register(self, interface, implementation):
        self._registry[interface] = implementation

    def resolve(self, interface):
        return self._registry[interface]

    def has(self, interface):
        return interface in self._registry

# Register implementations
provider = SimpleDependencyProvider()
provider.register(StoragePort, MinIOStorageAdapter())
provider.register(CachePort, RedisCacheAdapter())

# Resolve in route handlers
storage = provider.resolve(StoragePort)
```

## Error Handling

Use domain exceptions for structured error responses:

```python
from shared.exceptions import NotFoundError, ValidationError

@router.get("/{detection_id}")
async def get_detection(detection_id: str):
    detection = await repo.find_by_id(detection_id)
    if detection is None:
        raise NotFoundError(
            message="Detection not found",
            entity_type="Detection",
            entity_id=detection_id,
        )
    return detection
```

FastAPI will automatically convert `VisionAIError` subclasses to `ErrorResponseSchema` responses.
