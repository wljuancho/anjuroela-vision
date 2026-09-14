"""Unit tests for the onnx compute settings group.

Verifies sensible defaults, environment overrides, mounting inside
``VisionAISettings``, and rejection of invalid configuration values.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from config.settings import ComputeSettings, VisionAISettings

pytestmark = pytest.mark.unit


class TestComputeSettingsDefaults:
    def test_defaults_are_headless_cpu_yolox(self) -> None:
        settings = ComputeSettings()

        assert settings.runtime == "headless"
        assert settings.model_name == "yolox-nano"
        assert settings.model_path == ""
        assert settings.input_size == [416, 416]
        assert settings.execution_providers == ["CPUExecutionProvider"]
        assert settings.confidence_threshold == 0.5
        assert settings.nms_threshold == 0.4

    def test_mounted_in_vision_ai_settings(self) -> None:
        settings = VisionAISettings()

        assert isinstance(settings.compute, ComputeSettings)
        assert settings.compute.runtime == "headless"
        assert settings.compute.execution_providers == ["CPUExecutionProvider"]


class TestComputeSettingsOverrides:
    def test_construction_overrides(self, monkeypatch) -> None:
        monkeypatch.delenv("VISION_COMPUTE_RUNTIME", raising=False)
        settings = ComputeSettings(
            runtime="onnx",
            model_path="benchmarks/models/yolox_nano.onnx",
            input_size=[416, 416],
            execution_providers=["CPUExecutionProvider"],
            confidence_threshold=0.35,
            nms_threshold=0.45,
        )

        assert settings.runtime == "onnx"
        assert settings.model_path == "benchmarks/models/yolox_nano.onnx"
        assert settings.confidence_threshold == 0.35
        assert settings.nms_threshold == 0.45

    def test_env_override_runtime(self, monkeypatch) -> None:
        monkeypatch.setenv("VISION_COMPUTE_RUNTIME", "onnx")
        settings = ComputeSettings()

        assert settings.runtime == "onnx"

    def test_env_override_threshold(self, monkeypatch) -> None:
        monkeypatch.setenv("VISION_COMPUTE_CONFIDENCE_THRESHOLD", "0.8")
        settings = ComputeSettings()

        assert settings.confidence_threshold == 0.8


class TestComputeSettingsValidation:
    def test_unknown_runtime_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ComputeSettings(runtime="tpu")

    def test_empty_providers_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ComputeSettings(execution_providers=[])

    def test_invalid_input_size_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ComputeSettings(input_size=[416])

        with pytest.raises(ValidationError):
            ComputeSettings(input_size=[416, 0])

    def test_out_of_range_threshold_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ComputeSettings(confidence_threshold=1.5)

        with pytest.raises(ValidationError):
            ComputeSettings(nms_threshold=-0.1)

    def test_absolute_windows_model_path_rejected(self) -> None:
        for path in (r"C:\models\yolox_nano.onnx", "C:/models/yolox_nano.onnx", "/models/yolo.onnx"):
            with pytest.raises(ValidationError):
                ComputeSettings(model_path=path)

    def test_relative_model_path_accepted(self) -> None:
        settings = ComputeSettings(model_path="benchmarks/models/yolox_nano.onnx")
        assert settings.model_path == "benchmarks/models/yolox_nano.onnx"