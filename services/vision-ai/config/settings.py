from __future__ import annotations

from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class AppSettings(BaseSettings):
    """Application-level settings."""

    model_config = {"env_prefix": "VISION_APP_"}

    name: str = Field(default="angel-vision-ai", description="Application name")
    environment: str = Field(default="development", description="Deployment environment")
    debug: bool = Field(default=False, description="Enable debug mode")
    log_level: str = Field(default="INFO", description="Logging level")
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")
    workers: int = Field(default=1, description="Number of worker processes")


class RedisSettings(BaseSettings):
    """Redis connection settings."""

    model_config = {"env_prefix": "VISION_REDIS_"}

    host: str = Field(default="localhost", description="Redis host")
    port: int = Field(default=6379, description="Redis port")
    db: int = Field(default=0, description="Redis database number")
    password: Optional[str] = Field(default=None, description="Redis password")
    ssl: bool = Field(default=False, description="Enable SSL connection")
    max_connections: int = Field(default=10, description="Connection pool size")


class MinIOSettings(BaseSettings):
    """MinIO object storage settings."""

    model_config = {"env_prefix": "VISION_MINIO_"}

    endpoint: str = Field(default="localhost:9000", description="MinIO endpoint")
    access_key: str = Field(default="minioadmin", description="MinIO access key")
    secret_key: str = Field(default="minioadmin", description="MinIO secret key")
    secure: bool = Field(default=False, description="Use HTTPS")
    bucket_name: str = Field(default="angel-vision", description="Default bucket name")
    region: str = Field(default="us-east-1", description="MinIO region")


class PipelineSettings(BaseSettings):
    """AI pipeline configuration settings."""

    model_config = {"env_prefix": "VISION_PIPELINE_"}

    batch_size: int = Field(default=1, description="Inference batch size")
    max_workers: int = Field(default=4, description="Max pipeline worker threads")
    model_timeout: int = Field(default=30, description="Model inference timeout in seconds")
    confidence_threshold: float = Field(default=0.5, description="Detection confidence threshold")
    enable_gpu: bool = Field(default=False, description="Enable GPU acceleration")


class VisionAISettings(BaseSettings):
    """Root settings class aggregating all configuration groups.

    Loads configuration from environment variables and .env files.
    Each group is namespaced with its own env prefix.
    """

    app: AppSettings = Field(default_factory=AppSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    minio: MinIOSettings = Field(default_factory=MinIOSettings)
    pipeline: PipelineSettings = Field(default_factory=PipelineSettings)
