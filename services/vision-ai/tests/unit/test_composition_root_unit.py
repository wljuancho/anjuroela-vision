"""Unit tests for the composition root.

Verifies the root builds a working DI container, registers the runtime and
pipeline components as lazy singletons, wires the headless detection engine
and the ``analyze`` pipeline, and does NOT register fake port
implementations. The registration hooks are exercised with test doubles only.
"""

from __future__ import annotations

import pytest

from config.settings import VisionAISettings
from shared.ports import StoragePort

from app.api.dependency_provider import ContainerDependencyProvider
from app.api.interfaces import DependencyProvider
from app.application.use_cases.interfaces import AnalyzeVideoUseCase
from app.engines import IDetectionEngine
from app.engines.detection.headless import HeadlessDetectionEngine
from app.pipelines.builder import PipelineBuilder
from app.pipelines.context import PipelineContext
from app.pipelines.manager import PipelineManager
from app.pipelines.registry import PipelineRegistry
from app.runtime.command_bus import CommandBus
from app.runtime.composition import CompositionRoot, build_composition_root
from app.runtime.engine_registry import EngineRegistry
from app.runtime.event_bus import EventBus
from app.runtime.exceptions import ContainerResolutionError
from app.runtime.lifecycle import LifecycleCoordinator

pytestmark = pytest.mark.unit


class StubDetectorBase:
    """Abstraction a future detection engine would implement."""


class StubEngine(StubDetectorBase):
    """Minimal lifecycle-conformant engine used only to exercise the hook."""

    async def initialize(self, config: dict) -> None:
        pass

    async def start(self) -> None:
        pass

    async def stop(self) -> None:
        pass


class NoOpStep:
    name = "noop"

    async def run(self, context: PipelineContext) -> str:
        context.set("ran", True)
        return "ok"


@pytest.fixture
def root(test_settings: VisionAISettings) -> CompositionRoot:
    return build_composition_root(settings=test_settings)


class TestCompositionRootBuild:
    def test_default_build_creates_default_settings(self) -> None:
        root = build_composition_root()
        assert isinstance(root.settings, VisionAISettings)

    def test_provided_settings_are_registered_and_resolved(self, root, test_settings) -> None:
        assert root.settings is test_settings
        assert root.container.resolve(VisionAISettings) is test_settings

    def test_runtime_and_pipeline_components_resolve(self, root) -> None:
        for abstraction in (
            EngineRegistry,
            EventBus,
            CommandBus,
            LifecycleCoordinator,
            PipelineRegistry,
            PipelineManager,
            AnalyzeVideoUseCase,
        ):
            assert root.container.resolve(abstraction) is not None

    def test_components_are_lazy_singletons(self, root) -> None:
        assert root.container.resolve(EngineRegistry) is root.container.resolve(EngineRegistry)
        assert root.container.resolve(EventBus) is root.container.resolve(EventBus)
        assert root.container.resolve(CommandBus) is root.container.resolve(CommandBus)
        assert root.container.resolve(LifecycleCoordinator) is root.container.resolve(
            LifecycleCoordinator
        )
        assert root.container.resolve(PipelineRegistry) is root.container.resolve(PipelineRegistry)
        assert root.container.resolve(PipelineManager) is root.container.resolve(PipelineManager)
        assert root.container.resolve(AnalyzeVideoUseCase) is root.container.resolve(
            AnalyzeVideoUseCase
        )

    def test_headless_detection_engine_is_registered(self, root) -> None:
        engine = root.registry.resolve("detection")
        assert isinstance(engine, HeadlessDetectionEngine)
        assert root.container.resolve(IDetectionEngine) is engine

    def test_analyze_pipeline_is_registered(self, root) -> None:
        assert "analyze" in root.pipeline_registry.names()


class TestNoFakeImplementations:
    def test_detection_engine_contract_is_bound_to_headless(self, root) -> None:
        assert root.container.has(IDetectionEngine) is True
        assert isinstance(root.container.resolve(IDetectionEngine), HeadlessDetectionEngine)

    def test_port_abstractions_are_not_registered(self, root) -> None:
        assert root.container.has(StoragePort) is False
        with pytest.raises(ContainerResolutionError):
            root.container.resolve(StoragePort)


class TestRegistrationHooks:
    def test_register_engine_hook_binds_registry_and_container(self, root) -> None:
        engine = StubEngine()
        root.register_engine("detection", "stub-detector-1", engine, StubDetectorBase)

        assert root.registry.resolve_by_id("stub-detector-1") is engine
        assert root.container.resolve(StubDetectorBase) is engine
        assert root.container.has(StubDetectorBase) is True

    @pytest.mark.asyncio
    async def test_register_pipeline_hook_registers_and_executes(self, root) -> None:
        definition = PipelineBuilder("smoke").add_step(NoOpStep()).build()
        root.register_pipeline(definition)

        assert "smoke" in root.pipeline_registry.names()
        result = await root.pipeline_manager.execute("smoke")
        assert result.pipeline_name == "smoke"
        assert [name for name, _ in result.step_results] == ["noop"]

    def test_register_adapter_hook_binds_an_implementation(self, root) -> None:
        class FakeStorage:
            def ping(self) -> str:
                return "pong"

        adapter = FakeStorage()
        root.register_adapter(StoragePort, adapter)

        assert root.container.resolve(StoragePort) is adapter
        assert root.container.has(StoragePort) is True


class TestDependencyProvider:
    def test_provider_satisfies_the_dependency_provider_protocol(self, root) -> None:
        provider = ContainerDependencyProvider(root.container)
        assert isinstance(provider, DependencyProvider)

    def test_provider_registers_resolves_and_checks(self, root) -> None:
        class FakePort:
            def ping(self) -> str:
                return "pong"

        provider = ContainerDependencyProvider(root.container)
        assert provider.has(FakePort) is False

        implementation = FakePort()
        provider.register(FakePort, implementation)

        assert provider.has(FakePort) is True
        assert provider.resolve(FakePort) is implementation
        assert provider.resolve(FakePort).ping() == "pong"

    def test_provider_raising_resolution_propagates_container_error(self, root) -> None:
        provider = ContainerDependencyProvider(root.container)
        with pytest.raises(ContainerResolutionError):
            provider.resolve(StoragePort)
