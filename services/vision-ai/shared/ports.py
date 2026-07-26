from __future__ import annotations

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
