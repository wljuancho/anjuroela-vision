"""In-process StoragePort adapter with isolated per-instance state."""

from __future__ import annotations


class StorageKeyError(KeyError):
    """Raised when an object is missing from in-process storage."""


class InMemoryStorage:
    """A real in-process implementation of the StoragePort protocol.

    Objects are kept per instance in a dict keyed by ``(bucket, key)``, so
    each instance is fully isolated and no test observes another test's data.
    """

    def __init__(self) -> None:
        self._objects: dict[tuple[str, str], tuple[bytes, str]] = {}

    @property
    def objects(self) -> dict[tuple[str, str], tuple[bytes, str]]:
        """All ``(bucket, key) -> (data, content_type)`` pairs currently stored."""
        return dict(self._objects)

    def contains(self, bucket: str, key: str) -> bool:
        """Return whether an object exists at the given location."""
        return (bucket, key) in self._objects

    async def upload(
        self,
        bucket: str,
        key: str,
        data: bytes,
        content_type: str = "application/octet-stream",
    ) -> str:
        """Store the data and return a synthetic object URL."""
        self._objects[(bucket, key)] = (bytes(data), content_type)
        return f"memory://{bucket}/{key}"

    async def download(self, bucket: str, key: str) -> bytes:
        """Return the stored data for an object."""
        try:
            return self._objects[(bucket, key)][0]
        except KeyError:
            raise StorageKeyError(f"Object '{key}' not found in bucket '{bucket}'") from None

    async def delete(self, bucket: str, key: str) -> bool:
        """Delete an object, returning True if it existed."""
        if (bucket, key) in self._objects:
            del self._objects[(bucket, key)]
            return True
        return False

    async def get_presigned_url(self, bucket: str, key: str, expires: int = 3600) -> str:
        """Return a synthetic pre-signed URL for an existing object."""
        if not self.contains(bucket, key):
            raise StorageKeyError(f"Object '{key}' not found in bucket '{bucket}'")
        return f"memory://presigned/{bucket}/{key}?expires={expires}"
