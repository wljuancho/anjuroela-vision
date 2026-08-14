"""FastAPI dependency providers backed by the composition root.

Route handlers and use cases receive runtime services through FastAPI's
dependency injection instead of touching the container directly. The
``/analyze`` endpoint will consume these providers once its stub is
replaced with a real pipeline invocation.
"""

from __future__ import annotations

from fastapi import Request

from app.pipelines.manager import PipelineManager
from app.runtime.composition import CompositionRoot


def get_composition_root(request: Request) -> CompositionRoot:
    """Resolve the application's composition root from request state."""
    return request.app.state.composition_root


def get_pipeline_manager(request: Request) -> PipelineManager:
    """Resolve the PipelineManager wired into the app at startup."""
    return request.app.state.composition_root.pipeline_manager
