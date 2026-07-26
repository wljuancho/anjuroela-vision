from __future__ import annotations

from typing import Any, Optional
from unittest.mock import AsyncMock, MagicMock


class MockFactory:
    """Factory for creating pre-configured mock objects for common ports.

    Provides sensible default return values for each port method,
    making tests easier to write and more predictable.
    """

    @staticmethod
    def create_storage_mock() -> MagicMock:
        """Create a mock implementing the StoragePort protocol.

        Default behaviors:
        - upload: returns a fake URL
        - download: returns empty bytes
        - delete: returns True
        - get_presigned_url: returns a fake URL
        """
        mock = MagicMock()
        mock.upload = AsyncMock(return_value="http://minio:9000/test-bucket/test-key")
        mock.download = AsyncMock(return_value=b"")
        mock.delete = AsyncMock(return_value=True)
        mock.get_presigned_url = AsyncMock(return_value="http://minio:9000/presigned")
        return mock

    @staticmethod
    def create_cache_mock() -> MagicMock:
        """Create a mock implementing the CachePort protocol.

        Default behaviors:
        - get: returns None (cache miss)
        - set: returns None
        - delete: returns True
        - exists: returns False
        - flush: returns None

        The mock uses an internal dict to simulate in-memory storage.
        """
        store: dict[str, bytes] = {}

        mock = MagicMock()

        async def get(key: str) -> Optional[bytes]:
            return store.get(key)

        async def set(key: str, value: bytes, ttl: Optional[int] = None) -> None:
            store[key] = value

        async def delete(key: str) -> bool:
            if key in store:
                del store[key]
                return True
            return False

        async def exists(key: str) -> bool:
            return key in store

        async def flush() -> None:
            store.clear()

        mock.get = AsyncMock(side_effect=get)
        mock.set = AsyncMock(side_effect=set)
        mock.delete = AsyncMock(side_effect=delete)
        mock.exists = AsyncMock(side_effect=exists)
        mock.flush = AsyncMock(side_effect=flush)
        mock._store = store  # Expose for test assertions
        return mock

    @staticmethod
    def create_broker_mock() -> MagicMock:
        """Create a mock implementing the MessageBrokerPort protocol.

        Default behaviors:
        - publish: returns None
        - subscribe: returns None
        - disconnect: returns None
        """
        mock = MagicMock()
        mock.publish = AsyncMock(return_value=None)
        mock.subscribe = AsyncMock(return_value=None)
        mock.disconnect = AsyncMock(return_value=None)
        return mock

    @staticmethod
    def create_uow_mock() -> MagicMock:
        """Create a mock implementing the UnitOfWork protocol.

        The mock tracks commit/rollback calls and supports async context manager.
        """
        mock = MagicMock()
        mock.commit = AsyncMock(return_value=None)
        mock.rollback = AsyncMock(return_value=None)
        mock.__aenter__ = AsyncMock(return_value=mock)
        mock.__aexit__ = AsyncMock(return_value=None)
        return mock
