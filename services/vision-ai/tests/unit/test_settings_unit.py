"""Sample unit tests: config settings and shared conftest fixtures.

Both target importable modules (``config.settings`` and the runtime
components exposed through the shared fixtures) and are fully isolated,
deterministic, and headless.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from config.settings import VisionAISettings

pytestmark = pytest.mark.unit


class TestVisionAISettingsUnit:
    def test_fixture_returns_test_defaults(self, test_settings: VisionAISettings) -> None:
        assert test_settings.app.name == "angel-vision-ai-test"
        assert test_settings.app.environment == "test"
        assert test_settings.redis.port == 6380
        assert test_settings.minio.bucket_name == "test-bucket"
        assert test_settings.pipeline.enable_gpu is False

    def test_direct_construction_uses_defaults(self) -> None:
        settings = VisionAISettings()
        assert settings.app.environment == "development"
        assert settings.redis.host == "localhost"
        assert settings.pipeline.confidence_threshold == 0.5

    def test_invalid_field_types_are_rejected(self) -> None:
        with pytest.raises(ValidationError):
            VisionAISettings(app={"name": "broken", "port": "not-an-int"})
