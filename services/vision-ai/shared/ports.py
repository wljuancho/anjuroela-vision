from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional, Protocol, runtime_checkable


@runtime_checkable
class MessageBrokerPort(Protocol):
    """Port for publishing and consuming messages from a broker.

    Implementations handle Redis pub/sub, RabbitMQ, or any messaging system.
    Use case layer depends on this port; infrastructure provides the adapter.
    """

    async def publish(self, topic: str, message: dict[str, Any]) -> None:
        """Publish a message to a topic."""
        ...

    async def subscribe(self, topic: str, callback: Any) -> None:
        """Subscribe to a topic with an async callback."""
        ...

    async def disconnect(self) -> None:
        """Disconnect from the message broker."""
        ...


@runtime_checkable
class StoragePort(Protocol):
    """Port for object storage operations (MinIO, S3, etc.).

    Implementations handle file upload, download, and deletion.
    The vision service stores video frames, model artifacts, and reports.
    """

    async def upload(
        self,
        bucket: str,
        key: str,
        data: bytes,
        content_type: str = "application/octet-stream",
    ) -> str:
        """Upload data to storage. Returns the object URL."""
        ...

    async def download(self, bucket: str, key: str) -> bytes:
        """Download data from storage."""
        ...

    async def delete(self, bucket: str, key: str) -> bool:
        """Delete an object from storage. Returns True if deleted."""
        ...

    async def get_presigned_url(self, bucket: str, key: str, expires: int = 3600) -> str:
        """Generate a pre-signed URL for direct access."""
        ...


@runtime_checkable
class CachePort(Protocol):
    """Port for caching operations (Redis, in-memory, etc.).

    Implementations handle key-value caching with TTL support.
    Used for caching detection results, model predictions, and session data.
    """

    async def get(self, key: str) -> Optional[bytes]:
        """Retrieve a value from cache. Returns None if not found."""
        ...

    async def set(
        self,
        key: str,
        value: bytes,
        ttl: Optional[int] = None,
    ) -> None:
        """Store a value in cache with optional TTL in seconds."""
        ...

    async def delete(self, key: str) -> bool:
        """Remove a key from cache. Returns True if deleted."""
        ...

    async def exists(self, key: str) -> bool:
        """Check if a key exists in cache."""
        ...

    async def flush(self) -> None:
        """Clear all cached data."""
        ...


@dataclass(frozen=True)
class ComponentStatus:
    """Health status reported by a component through the health check port.

    Attributes:
        name: Component identifier.
        status: Liveness/readiness status (e.g. "healthy", "degraded", "unhealthy").
        details: Optional structured details about the component state.
    """

    name: str
    status: str
    details: dict[str, Any] = field(default_factory=dict)


@runtime_checkable
class ComputeRuntimePort(Protocol):
    """Port for model execution across compute backends.

    One interface abstracts ONNX Runtime, PyTorch, TensorRT, CUDA, and CPU
    runtimes. Consumers depend only on this port, never on a concrete
    backend, so the runtime can be swapped by selecting another adapter.
    """

    @property
    def device_type(self) -> str:
        """Device type of the runtime (e.g. "cuda", "cpu", "tensorrt")."""
        ...

    @property
    def available_device(self) -> str:
        """Identifier of the device currently in use (e.g. "cuda:0")."""
        ...

    @property
    def supported_precision(self) -> list[str]:
        """Precisions supported by the runtime (e.g. ["fp32", "fp16"])."""
        ...

    async def load_model(self, model_id: str, model_path: str, options: Optional[dict[str, Any]] = None) -> str:
        """Load a model and return a handle usable for inference."""
        ...

    async def infer(
        self,
        model_handle: str,
        input_data: Any,
        params: Optional[dict[str, Any]] = None,
    ) -> Any:
        """Run inference for the given input and return the raw result."""
        ...

    async def release_model(self, model_handle: str) -> None:
        """Release a loaded model and its associated resources."""
        ...


@runtime_checkable
class VisionPort(Protocol):
    """Port for frame and image operations (e.g. OpenCV).

    Consumers work through this abstraction so the concrete vision library
    can be replaced without changing engine code.
    """

    async def read_frame(self, source: str, frame_number: int = 0) -> Any:
        """Read a frame from a source (path, device, or reference)."""
        ...

    async def convert(self, frame: Any, target_format: str) -> Any:
        """Convert a frame to another format/color space."""
        ...

    async def resize(self, frame: Any, width: int, height: int) -> Any:
        """Resize a frame to the given dimensions."""
        ...

    async def draw(self, frame: Any, overlay: dict[str, Any]) -> Any:
        """Draw an overlay (boxes, labels, lines) onto a frame."""
        ...


@runtime_checkable
class LoggingPort(Protocol):
    """Port for structured logging.

    Adapters map level/message/fields onto a concrete logger without
    coupling consumers to a specific logging library.
    """

    async def log(
        self,
        level: str,
        message: str,
        fields: Optional[dict[str, Any]] = None,
    ) -> None:
        """Write a structured log record."""
        ...


@runtime_checkable
class SpanHandle(Protocol):
    """Handle to an in-flight tracing span."""

    def set_attribute(self, key: str, value: Any) -> None:
        """Set an attribute on the span."""
        ...

    def finish(self) -> None:
        """Finish the span."""
        ...


@runtime_checkable
class TelemetryPort(Protocol):
    """Port for tracing and telemetry collection.

    Adapters map spans onto a concrete tracer without coupling consumers
    to a specific tracing library.
    """

    def start_span(self, name: str, attributes: Optional[dict[str, Any]] = None) -> SpanHandle:
        """Start a new tracing span."""
        ...


@runtime_checkable
class MetricsPort(Protocol):
    """Port for metrics collection.

    Adapters map records onto a concrete metrics backend without coupling
    consumers to a specific collector.
    """

    def record(
        self,
        name: str,
        value: float,
        labels: Optional[dict[str, str]] = None,
    ) -> None:
        """Record a metric value for the given name and labels."""
        ...

    def increment(
        self,
        name: str,
        amount: float = 1.0,
        labels: Optional[dict[str, str]] = None,
    ) -> None:
        """Increment a counter metric."""
        ...


@runtime_checkable
class HealthCheckPort(Protocol):
    """Port for reporting component liveness/readiness."""

    async def check(self) -> ComponentStatus:
        """Return the current health status of the component."""
        ...
