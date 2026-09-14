"""Composition root for the vision-ai service.

Builds and wires the runtime infrastructure once at startup. The root
registers settings, the runtime components (engine registry, buses,
lifecycle coordinator) and the pipeline infrastructure (registry,
manager) in the DI ``Container``, and exposes registration hooks for
engines, pipelines and port adapters.

Engine contracts are **not** registered with fake implementations:
until concrete engines/adapters exist, resolving their abstractions from
the container raises a typed ``ContainerResolutionError``. The hooks
below exist so concrete engines and adapters can be registered when they
are implemented.
"""

from __future__ import annotations

import warnings
from typing import Any, Optional

from config.settings import VisionAISettings

from app.application.use_cases.analyze_video import AnalyzeVideoUseCaseImpl
from app.application.use_cases.interfaces import AnalyzeVideoUseCase
from app.engines.detection import IDetectionEngine
from app.engines.detection.headless import HeadlessDetectionEngine
from app.engines.detection.onnx import YOLOXOnnxDetectionEngine
from app.engines.recognition import IRecognitionEngine
from app.pipelines.builder import PipelineBuilder, PipelineDefinition
from app.pipelines.manager import PipelineManager
from app.pipelines.registry import PipelineRegistry
from app.pipelines.steps import DetectionStep, IngestStep, RecognitionStep, SessionFinalizeStep

from .command_bus import CommandBus
from .container import Container
from .engine_registry import EngineRegistry
from .event_bus import EventBus
from .lifecycle import LifecycleCoordinator


class CompositionRoot:
    """Central wiring point that builds and connects service dependencies.

    Constructed once at startup from ``build_composition_root``. All
    components are registered in the container as lazy singletons so the
    same instances are shared across resolvers.
    """

    def __init__(
        self,
        settings: VisionAISettings,
        recognition_engine: Optional[IRecognitionEngine] = None,
    ) -> None:
        self.settings: VisionAISettings = settings
        self._recognition_engine = recognition_engine
        self.container = Container()
        self._register_settings()
        self._register_runtime()
        self._register_engines()
        self._register_pipelines()
        self._register_application()

    def _register_settings(self) -> None:
        self.container.register(VisionAISettings, lambda c: self.settings)

    def _register_runtime(self) -> None:
        self.container.register(EngineRegistry, lambda c: EngineRegistry())
        self.container.register(EventBus, lambda c: EventBus())
        self.container.register(CommandBus, lambda c: CommandBus())
        self.container.register(
            LifecycleCoordinator,
            lambda c: LifecycleCoordinator(c.resolve(EngineRegistry)),
        )

    def _register_engines(self) -> None:
        detection_engine = self._resolve_detection_engine()
        self.register_engine(
            "detection",
            detection_engine.engine_id,
            detection_engine,
            IDetectionEngine,
        )
        if self._recognition_engine is not None:
            self.register_engine(
                "recognition",
                self._recognition_engine.engine_id,
                self._recognition_engine,
                IRecognitionEngine,
            )

    def _resolve_detection_engine(self) -> Any:
        """Return the active detection engine, falling back to headless.

        When ``compute.runtime`` is ``onnx`` the real YOLOX engine is built
        eagerly (loading its session at wiring time). If loading fails
        (missing model, invalid provider, or ``onnxruntime`` not installed)
        the headless engine stays as the default, so the analyze pipeline
        never breaks. A single active detection engine is registered.
        """
        compute = self.settings.compute
        if compute.runtime == "onnx":
            engine = YOLOXOnnxDetectionEngine(
                model_id=compute.model_name,
                model_path=compute.model_path,
                input_size=tuple(compute.input_size),
                execution_providers=list(compute.execution_providers),
                confidence_threshold=compute.confidence_threshold,
                nms_threshold=compute.nms_threshold,
            )
            if engine.ready:
                return engine
            warnings.warn(
                f"ONNX detection runtime could not load model "
                f"'{compute.model_path}': {engine.load_error}. "
                "Falling back to the headless detection engine.",
                stacklevel=2,
            )
        return HeadlessDetectionEngine()

    def _register_pipelines(self) -> None:
        self.container.register(PipelineRegistry, lambda c: PipelineRegistry())
        self.container.register(
            PipelineManager,
            lambda c: PipelineManager(c.resolve(PipelineRegistry)),
        )
        self._register_analyze_pipeline()

    def _register_analyze_pipeline(self) -> None:
        builder = (
            PipelineBuilder("analyze")
            .add_step(IngestStep())
            .add_step(DetectionStep(self.container.resolve(IDetectionEngine)))
        )
        if self.container.has(IRecognitionEngine):
            builder.add_step(RecognitionStep(self.container.resolve(IRecognitionEngine)))
        definition = builder.add_step(SessionFinalizeStep("analyze")).build()
        self.register_pipeline(definition)

    def _register_application(self) -> None:
        self.container.register(
            AnalyzeVideoUseCase,
            lambda c: AnalyzeVideoUseCaseImpl(c.resolve(PipelineManager)),
        )

    @property
    def registry(self) -> EngineRegistry:
        """The shared engine registry."""
        return self.container.resolve(EngineRegistry)

    @property
    def event_bus(self) -> EventBus:
        """The shared in-process event bus."""
        return self.container.resolve(EventBus)

    @property
    def command_bus(self) -> CommandBus:
        """The shared in-process command bus."""
        return self.container.resolve(CommandBus)

    @property
    def lifecycle(self) -> LifecycleCoordinator:
        """The lifecycle coordinator bound to the shared registry."""
        return self.container.resolve(LifecycleCoordinator)

    @property
    def pipeline_registry(self) -> PipelineRegistry:
        """The shared pipeline registry."""
        return self.container.resolve(PipelineRegistry)

    @property
    def pipeline_manager(self) -> PipelineManager:
        """The pipeline manager bound to the shared registry."""
        return self.container.resolve(PipelineManager)

    @property
    def analyze_video_use_case(self) -> AnalyzeVideoUseCase:
        """The analyze video use case bound to the shared pipeline manager."""
        return self.container.resolve(AnalyzeVideoUseCase)

    def register_engine(
        self,
        engine_type: str,
        engine_id: str,
        engine: Any,
        interface: Optional[type] = None,
    ) -> None:
        """Register a concrete engine in the registry and optionally the container.

        The engine is registered under its type and identifier in the
        ``EngineRegistry``. If ``interface`` is given, the same instance is
        bound to that abstraction in the container so consumers can resolve
        it through dependency injection.

        Args:
            engine_type: Engine type, validated against the known contracts.
            engine_id: Unique identifier for this engine instance.
            engine: The concrete engine instance.
            interface: Optional contract abstraction to bind the instance to.
        """
        self.registry.register(engine_type, engine_id, engine)
        if interface is not None:
            self.container.register(interface, lambda c: engine)

    def register_pipeline(self, definition: PipelineDefinition) -> None:
        """Register a pipeline definition under its name."""
        self.pipeline_registry.register(definition)

    def register_adapter(self, interface: type, implementation: Any) -> None:
        """Bind a port abstraction to a concrete adapter instance."""
        self.container.register(interface, lambda c: implementation)


def build_composition_root(
    settings: Optional[VisionAISettings] = None,
    recognition_engine: Optional[IRecognitionEngine] = None,
) -> CompositionRoot:
    """Build a composition root with the provided or default settings."""
    return CompositionRoot(settings or VisionAISettings(), recognition_engine)
