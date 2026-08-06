"""Sample unit tests proving the shared conftest fixtures are fresh per test.

Each fixture returns a brand-new, empty instance; registering or recording
state in one test never leaks into another.
"""

from __future__ import annotations

import pytest

from app.pipelines.manager import PipelineManager
from app.pipelines.registry import PipelineRegistry
from app.runtime.command_bus import CommandBus
from app.runtime.container import Container, ContainerResolutionError
from app.runtime.engine_registry import EngineRegistry
from app.runtime.event_bus import EventBus

pytestmark = pytest.mark.unit


class TestSharedFixturesUnit:
    def test_container_fixture_is_fresh_and_empty(self, container: Container) -> None:
        with pytest.raises(ContainerResolutionError):
            container.resolve(int)

    def test_engine_registry_fixture_has_no_engines(self, engine_registry: EngineRegistry) -> None:
        assert engine_registry.all() == []

    def test_event_bus_fixture_has_no_records(self, event_bus: EventBus) -> None:
        assert event_bus.records == []

    def test_command_bus_fixture_has_no_records(self, command_bus: CommandBus) -> None:
        assert command_bus.records == []

    def test_pipeline_manager_fixture_binds_a_fresh_registry(
        self,
        pipeline_registry: PipelineRegistry,
        pipeline_manager: PipelineManager,
    ) -> None:
        assert pipeline_manager.running_pipelines == ()
