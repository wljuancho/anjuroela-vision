# Config Module

Environment-aware configuration for the Vision AI service.

## Overview

The config module provides typed, validated settings using Pydantic `BaseSettings`.
All configuration is loaded from environment variables with the `VISION_` prefix.

## Structure

```
config/
├── __init__.py
├── interfaces.py    # SettingsFactory protocol
├── settings.py      # VisionAISettings and grouped settings classes
└── README.md
```

## Settings Groups

| Class | Env Prefix | Purpose |
|-------|-----------|---------|
| `AppSettings` | `VISION_APP_` | Application name, environment, debug, server config |
| `RedisSettings` | `VISION_REDIS_` | Redis connection and pool settings |
| `MinIOSettings` | `VISION_MINIO_` | MinIO object storage connection |
| `PipelineSettings` | `VISION_PIPELINE_` | AI pipeline configuration (batch size, GPU, timeouts) |

## Usage

```python
from config.settings import VisionAISettings

# Loads from environment variables automatically
settings = VisionAISettings()

# Access grouped settings
print(settings.redis.host)       # VISION_REDIS_HOST or "localhost"
print(settings.pipeline.batch_size)  # VISION_PIPELINE_BATCH_SIZE or 1
```

## Environment Variables

### App Settings

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `VISION_APP_NAME` | str | `angel-vision-ai` | Application name |
| `VISION_APP_ENVIRONMENT` | str | `development` | Deployment environment |
| `VISION_APP_DEBUG` | bool | `false` | Enable debug mode |
| `VISION_APP_LOG_LEVEL` | str | `INFO` | Logging level |
| `VISION_APP_HOST` | str | `0.0.0.0` | Server host |
| `VISION_APP_PORT` | int | `8000` | Server port |
| `VISION_APP_WORKERS` | int | `1` | Number of workers |

### Redis Settings

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `VISION_REDIS_HOST` | str | `localhost` | Redis host |
| `VISION_REDIS_PORT` | int | `6379` | Redis port |
| `VISION_REDIS_DB` | int | `0` | Redis database |
| `VISION_REDIS_PASSWORD` | str | `None` | Redis password |
| `VISION_REDIS_SSL` | bool | `false` | Enable SSL |
| `VISION_REDIS_MAX_CONNECTIONS` | int | `10` | Pool size |

### MinIO Settings

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `VISION_MINIO_ENDPOINT` | str | `localhost:9000` | MinIO endpoint |
| `VISION_MINIO_ACCESS_KEY` | str | `minioadmin` | Access key |
| `VISION_MINIO_SECRET_KEY` | str | `minioadmin` | Secret key |
| `VISION_MINIO_SECURE` | bool | `false` | Use HTTPS |
| `VISION_MINIO_BUCKET_NAME` | str | `angel-vision` | Default bucket |
| `VISION_MINIO_REGION` | str | `us-east-1` | Region |

### Pipeline Settings

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `VISION_PIPELINE_BATCH_SIZE` | int | `1` | Inference batch size |
| `VISION_PIPELINE_MAX_WORKERS` | int | `4` | Worker threads |
| `VISION_PIPELINE_MODEL_TIMEOUT` | int | `30` | Inference timeout (sec) |
| `VISION_PIPELINE_CONFIDENCE_THRESHOLD` | float | `0.5` | Detection threshold |
| `VISION_PIPELINE_ENABLE_GPU` | bool | `false` | Enable GPU |

## Testing

Use the `SettingsFactory` protocol to inject custom settings in tests:

```python
from config.interfaces import SettingsFactory
from config.settings import VisionAISettings

class TestSettingsFactory:
    def create(self) -> VisionAISettings:
        return VisionAISettings(
            app={"debug": True, "environment": "test"},
            redis={"host": "localhost", "port": 6380},
        )
```
