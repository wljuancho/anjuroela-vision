from __future__ import annotations

import re
from typing import List, Optional

from pydantic import Field, field_validator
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


class ComputeSettings(BaseSettings):
    """Configure the active detection compute runtime.

    Selects the engine family used behind the detection contract. The default
    runtime is ``headless``; setting it to ``onnx`` activates the real
    YOLOX-Nano engine through the ONNX Runtime adapter. GPU is never assumed:
    ``execution_providers`` defaults to the CPU provider and the adapter only
    reports devices/providers that are actually available.
    """

    model_config = {"env_prefix": "VISION_COMPUTE_"}

    runtime: str = Field(
        default="headless",
        description="Active detection runtime: 'headless' or 'onnx'",
    )
    model_name: str = Field(
        default="yolox-nano",
        description="Identifier of the active ONNX model",
    )
    model_path: str = Field(
        default="",
        description="Relative path to the ONNX model file",
    )
    input_size: List[int] = Field(
        default_factory=lambda: [416, 416],
        description="Expected model input size [width, height]",
    )
    execution_providers: List[str] = Field(
        default_factory=lambda: ["CPUExecutionProvider"],
        description="Requested ONNX Runtime execution providers",
    )
    confidence_threshold: float = Field(
        default=0.5,
        description="Default detection confidence threshold (0.0 to 1.0)",
    )
    nms_threshold: float = Field(
        default=0.4,
        description="NMS threshold reserved for the pending YOLOX decoder",
    )

    @field_validator("runtime")
    @classmethod
    def _validate_runtime(cls, value: str) -> str:
        if value not in ("headless", "onnx"):
            raise ValueError(
                f"Unknown compute runtime '{value}'. Allowed values: 'headless', 'onnx'"
            )
        return value

    @field_validator("model_path")
    @classmethod
    def _validate_model_path(cls, value: str) -> str:
        if value and (
            re.match(r"^[a-zA-Z]:[\\/]", value) or value.startswith(("/", "\\"))
        ):
            raise ValueError(
                "model_path must be a relative path, not an absolute path"
            )
        return value

    @field_validator("input_size")
    @classmethod
    def _validate_input_size(cls, value: List[int]) -> List[int]:
        if (
            len(value) != 2
            or any(not isinstance(item, int) or item < 1 for item in value)
        ):
            raise ValueError(
                "input_size must contain two positive integers [width, height]"
            )
        return value

    @field_validator("execution_providers")
    @classmethod
    def _validate_execution_providers(cls, value: List[str]) -> List[str]:
        if not value or any(not isinstance(item, str) or not item for item in value):
            raise ValueError("execution_providers must be a non-empty list of names")
        return value

    @field_validator("confidence_threshold", "nms_threshold")
    @classmethod
    def _validate_threshold(cls, value: float) -> float:
        if not 0.0 <= value <= 1.0:
            raise ValueError("Thresholds must be within the range 0.0 to 1.0")
        return value


class VisionAISettings(BaseSettings):
    """Root settings class aggregating all configuration groups.

    Loads configuration from environment variables and .env files.
    Each group is namespaced with its own env prefix.
    """

    app: AppSettings = Field(default_factory=AppSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    minio: MinIOSettings = Field(default_factory=MinIOSettings)
    pipeline: PipelineSettings = Field(default_factory=PipelineSettings)
    compute: ComputeSettings = Field(default_factory=ComputeSettings)
