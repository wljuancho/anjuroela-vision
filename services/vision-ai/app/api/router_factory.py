from __future__ import annotations

from typing import Any, Optional, Sequence

from fastapi import APIRouter


def create_router(
    prefix: str,
    tags: Optional[Sequence[str]] = None,
    dependencies: Optional[Sequence[Any]] = None,
) -> APIRouter:
    """Create a FastAPI router with standardized configuration.

    Provides a consistent way to create routers across the application,
    ensuring uniform prefix, tags, and dependency injection setup.

    Args:
        prefix: URL prefix for all routes in this router (e.g., "/api/v1/analyze").
        tags: OpenAPI tags for grouping endpoints in documentation.
        dependencies: FastAPI dependencies to apply to all routes.

    Returns:
        Configured APIRouter instance ready for route registration.

    Example:
        ```python
        router = create_router(prefix="/api/v1/detections", tags=["detections"])

        @router.get("/{detection_id}")
        async def get_detection(detection_id: str):
            return {"id": detection_id}
        ```
    """
    return APIRouter(
        prefix=prefix,
        tags=list(tags) if tags else [],
        dependencies=list(dependencies) if dependencies else [],
    )
