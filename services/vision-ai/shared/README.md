# Shared Kernel

Cross-cutting concerns shared across all modules of the Vision AI service.

## Structure

```
shared/
├── __init__.py
├── dto.py          # RequestDTO, ResponseDTO, ErrorDTO
├── exceptions.py   # VisionAIError hierarchy
├── ports.py        # MessageBrokerPort, StoragePort, CachePort
├── result.py       # Result[T, E] monad
└── README.md
```

## DTOs

Base classes for data transfer objects using Pydantic:

```python
from shared.dto import RequestDTO, ResponseDTO, ErrorDTO

class AnalyzeRequest(RequestDTO):
    video_url: str
    model: str = "default"

class AnalyzeResponse(ResponseDTO):
    results: dict
    confidence: float
```

## Result Monad

Use `Result[T, E]` instead of raising exceptions for expected domain failures:

```python
from shared.result import Result, Ok, Error

def find_detection(detection_id: str) -> Result[Detection, NotFoundError]:
    detection = repo.find_by_id(detection_id)
    if detection is None:
        return Error(NotFoundError("Detection not found", entity_id=detection_id))
    return Ok(detection)

# Usage
result = find_detection("123")
if result.is_ok():
    detection = result.unwrap()
else:
    error = result.error  # NotFoundError instance
```

### Methods

| Method | Ok result | Error result |
|--------|-----------|--------------|
| `is_ok()` | Returns `True` | Returns `False` |
| `is_error()` | Returns `False` | Returns `True` |
| `unwrap()` | Returns value | Raises the error |
| `map(fn)` | Applies fn to value | Returns self |

## Exceptions

Hierarchy of domain exceptions inheriting from `VisionAIError`:

```python
from shared.exceptions import (
    VisionAIError,      # Base exception
    NotFoundError,      # Entity/resource not found
    ValidationError,    # Input validation failure
    ConflictError,      # State conflict
    ExternalServiceError,  # External service failure
)

# All exceptions support structured error info
try:
    raise NotFoundError(
        message="Detection not found",
        entity_type="Detection",
        entity_id="123",
    )
except NotFoundError as e:
    print(e.error_code)   # "NOT_FOUND"
    print(e.to_dict())    # {"error_code": "NOT_FOUND", "message": "...", "details": {...}}
```

### Exception Chaining

Use the `cause` parameter to preserve the original exception:

```python
try:
    db.query(...)
except DatabaseError as e:
    raise ExternalServiceError(
        message="Database unavailable",
        service_name="postgres",
        cause=e,  # Preserves original exception as __cause__
    )
```

## Ports

Output port protocols for infrastructure adapters:

```python
from shared.ports import StoragePort

class MinIOStorageAdapter:
    async def upload(self, bucket: str, key: str, data: bytes, content_type: str = "application/octet-stream") -> str:
        # MinIO implementation
        ...
    async def download(self, bucket: str, key: str) -> bytes: ...
    async def delete(self, bucket: str, key: str) -> bool: ...
    async def get_presigned_url(self, bucket: str, key: str, expires: int = 3600) -> str: ...

# Use case depends on the port, not the implementation
async def store_video(storage: StoragePort, video_data: bytes) -> str:
    return await storage.upload("videos", "recording.mp4", video_data)
```

### Available Ports

| Port | Purpose |
|------|---------|
| `MessageBrokerPort` | Pub/sub messaging (Redis, RabbitMQ) |
| `StoragePort` | Object storage (MinIO, S3) |
| `CachePort` | Key-value caching (Redis, in-memory) |
