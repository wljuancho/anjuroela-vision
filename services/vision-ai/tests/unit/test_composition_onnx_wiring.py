"""Unit tests for the onnx detection runtime wiring in the composition root.

Covers the three wiring outcomes without requiring ``onnxruntime`` at import
time: headless default, onnx selected but load failure (fallback), and onnx
selected with a successfully loaded (patched) engine. The real load path is
exercised against the actual model in the integration/model-runtime suite.
"""

from __future__ import annotations

import pytest

from config.settings import VisionAISettings

from app.engines import IDetectionEngine
from app.engines.detection.headless import HeadlessDetectionEngine
from app.runtime.composition import build_composition_root

pytestmark = pytest.mark.unit


class FakeReadyEngine:
    """Stand-in for the real engine reporting a successful eager load."""

    engine_id = "yolox-onnx-detector-1"
    engine_type = "detection"
    ready = True
    load_error = None

    def __init__(self, **kwargs) -> None:
        self.kwargs = kwargs


def _settings_with_runtime(runtime: str, **compute_overrides) -> VisionAISettings:
    return VisionAISettings(
        compute={"runtime": runtime, **compute_overrides},
    )


class TestHeadlessDefault:
    def test_runtime_headless_resolves_headless_engine(self, test_settings) -> None:
        root = build_composition_root(settings=test_settings)

        engine = root.container.resolve(IDetectionEngine)
        assert isinstance(engine, HeadlessDetectionEngine)
        assert root.registry.resolve("detection") is engine


class TestOnnxFallback:
    def test_missing_model_falls_back_to_headless(self) -> None:
        settings = _settings_with_runtime(
            "onnx", model_path="no/such/model.onnx"
        )
        with pytest.warns(UserWarning, match="Falling back"):
            root = build_composition_root(settings=settings)

        engine = root.container.resolve(IDetectionEngine)
        assert isinstance(engine, HeadlessDetectionEngine)
        assert root.registry.resolve("detection") is engine

    def test_empty_model_path_falls_back_to_headless(self) -> None:
        settings = _settings_with_runtime("onnx")
        with pytest.warns(UserWarning, match="model_path is not configured"):
            root = build_composition_root(settings=settings)

        assert isinstance(root.container.resolve(IDetectionEngine), HeadlessDetectionEngine)

    def test_analyze_pipeline_still_registered_on_fallback(self) -> None:
        settings = _settings_with_runtime("onnx", model_path="no/such/model.onnx")
        with pytest.warns(UserWarning):
            root = build_composition_root(settings=settings)

        assert "analyze" in root.pipeline_registry.names()


class TestOnnxActive:
    def test_real_engine_is_bound_when_ready(self, monkeypatch) -> None:
        monkeypatch.setattr(
            "app.runtime.composition.YOLOXOnnxDetectionEngine",
            FakeReadyEngine,
        )
        settings = _settings_with_runtime(
            "onnx",
            model_path="benchmarks/models/yolox_nano.onnx",
            input_size=[416, 416],
            execution_providers=["CPUExecutionProvider"],
        )

        root = build_composition_root(settings=settings)

        engine = root.container.resolve(IDetectionEngine)
        assert isinstance(engine, FakeReadyEngine)
        assert root.registry.resolve("detection") is engine
        assert root.registry.resolve_by_id("yolox-onnx-detector-1") is engine
        assert engine.kwargs["model_id"] == "yolox-nano"
        assert engine.kwargs["model_path"] == "benchmarks/models/yolox_nano.onnx"
        assert engine.kwargs["input_size"] == (416, 416)
        assert engine.kwargs["execution_providers"] == ["CPUExecutionProvider"]
        assert "analyze" in root.pipeline_registry.names()