# Test Infrastructure

Base test fixtures, mock factories, and testing utilities for the Vision AI service.

## Structure

```
tests/
├── __init__.py
├── client.py          # create_test_client function
├── fixtures/
│   └── __init__.py    # test_settings, mock_repository fixtures
├── mocks/
│   └── __init__.py    # MockFactory class
└── README.md
```

## Fixtures

### test_settings

Provides a `VisionAISettings` instance with test-appropriate defaults:

```python
def test_something(test_settings):
    assert test_settings.app.environment == "test"
    assert test_settings.redis.host == "localhost"
    assert test_settings.redis.port == 6380
```

### mock_repository

Provides a MagicMock implementing the Repository protocol:

```python
def test_find_entity(mock_repository):
    mock_repository.find_by_id.return_value = Entity(id="123")
    entity = mock_repository.find_by_id("123")
    assert entity is not None
```

## Mock Factory

`MockFactory` creates pre-configured mocks for common ports:

```python
from tests.mocks import MockFactory

def test_with_storage():
    storage = MockFactory.create_storage_mock()
    # upload returns a fake URL by default
    url = await storage.upload("bucket", "key", b"data")
    assert url.startswith("http://")

def test_with_cache():
    cache = MockFactory.create_cache_mock()
    # Simulates in-memory storage
    await cache.set("key1", b"value1")
    value = await cache.get("key1")
    assert value == b"value1"

def test_with_broker():
    broker = MockFactory.create_broker_mock()
    await broker.publish("topic", {"event": "test"})

def test_with_uow():
    uow = MockFactory.create_uow_mock()
    async with uow:
        pass
    uow.commit.assert_called_once()
```

## Test Client

`create_test_client` wraps Starlette's TestClient:

```python
from fastapi import FastAPI
from tests.client import create_test_client

app = FastAPI()

@app.get("/health")
async def health():
    return {"status": "healthy"}

def test_health_endpoint():
    client = create_test_client(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_with_dependency_overrides():
    def override_dep():
        return "mocked"

    client = create_test_client(app, dependency_overrides={some_dep: override_dep})
    # Dependencies are overridden for this test
```

## Writing Tests

### Unit Tests

```python
class TestDetection:
    def test_mark_reviewed(self):
        detection = Detection(id="123", label="car", confidence=0.9)
        detection.mark_reviewed()
        assert detection.status == "reviewed"
        assert len(detection.collect_events()) == 1
```

### Integration Tests

```python
import pytest

class TestAnalyzeEndpoint:
    def test_analyze_returns_results(self, test_settings):
        client = create_test_client(app)
        response = client.post("/api/v1/analyze", json={"video_url": "http://..."})
        assert response.status_code == 200
```

### Using Mocks

```python
class TestStorageService:
    @pytest.mark.asyncio
    async def test_store_video(self):
        storage = MockFactory.create_storage_mock()
        service = StorageService(storage)

        url = await service.store_video(b"video-data")
        storage.upload.assert_called_once()
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov=shared --cov=config

# Run specific test file
pytest tests/test_example.py -v
```
