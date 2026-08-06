"""Shared fixtures for the vision-ai test pyramid.

All fixtures are function-scoped so every test receives a fresh, isolated
instance and no state leaks between tests. Settings/repository fixtures from
``tests.fixtures`` are re-exported here so they are available to every test
without explicit imports.
"""

from __future__ import annotations

import pytest

from app.pipelines.manager import PipelineManager
from app.pipelines.registry import PipelineRegistry
from app.runtime.command_bus import CommandBus
from app.runtime.container import Container
from app.runtime.engine_registry import EngineRegistry
from app.runtime.event_bus import EventBus
from tests.fixtures import mock_repository, test_settings

__all__ = [
    "test_settings",
    "mock_repository",
    "container",
    "engine_registry",
    "event_bus",
    "command_bus",
    "pipeline_registry",
    "pipeline_manager",
]


@pytest.fixture
def container() -> Container:
    """A fresh, empty dependency injection container."""
    return Container()


@pytest.fixture
def engine_registry() -> EngineRegistry:
    """A fresh engine registry with the default known engine types."""
    return EngineRegistry()


@pytest.fixture
def event_bus() -> EventBus:
    """A fresh event bus with no subscribers."""
    return EventBus()


@pytest.fixture
def command_bus() -> CommandBus:
    """A fresh command bus with no handlers."""
    return CommandBus()


@pytest.fixture
def pipeline_registry() -> PipelineRegistry:
    """A fresh pipeline registry with no registered pipelines."""
    return PipelineRegistry()


@pytest.fixture
def pipeline_manager(pipeline_registry: PipelineRegistry) -> PipelineManager:
    """A pipeline manager bound to a fresh registry."""
    return PipelineManager(pipeline_registry)
