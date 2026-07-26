from __future__ import annotations

from typing import Any, Optional

from fastapi import FastAPI
from starlette.testclient import TestClient


def create_test_client(
    app: FastAPI,
    dependency_overrides: Optional[dict[Any, Any]] = None,
    raise_server_exceptions: bool = True,
) -> TestClient:
    """Create a TestClient configured for testing.

    Provides a pre-configured Starlette TestClient bound to the given
    FastAPI application with optional dependency overrides.

    Args:
        app: The FastAPI application instance to test.
        dependency_overrides: Dictionary of dependency overrides for DI.
            Keys are dependency callables, values are their replacements.
        raise_server_exceptions: If True, server exceptions are raised
            instead of returning 500 responses. Defaults to True.

    Returns:
        Configured TestClient instance.

    Example:
        ```python
        from fastapi import FastAPI
        from tests.client import create_test_client

        app = FastAPI()

        @app.get("/health")
        async def health():
            return {"status": "healthy"}

        def test_health():
            client = create_test_client(app)
            response = client.get("/health")
            assert response.status_code == 200
            assert response.json() == {"status": "healthy"}
        ```
    """
    if dependency_overrides:
        for dep, override in dependency_overrides.items():
            app.dependency_overrides[dep] = override

    return TestClient(
        app,
        raise_server_exceptions=raise_server_exceptions,
    )
