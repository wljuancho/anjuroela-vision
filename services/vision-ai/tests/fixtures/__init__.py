from __future__ import annotations

from typing import Any, Optional
from unittest.mock import MagicMock

import pytest

from config.settings import VisionAISettings


@pytest.fixture
def test_settings() -> VisionAISettings:
    """Provide a VisionAISettings instance with test-appropriate defaults."""
    return VisionAISettings(
        app={
            "name": "angel-vision-ai-test",
            "environment": "test",
            "debug": True,
            "log_level": "DEBUG",
        },
        redis={
            "host": "localhost",
            "port": 6380,
            "db": 1,
        },
        minio={
            "endpoint": "localhost:9001",
            "access_key": "test",
            "secret_key": "test",
            "bucket_name": "test-bucket",
        },
        pipeline={
            "batch_size": 1,
            "max_workers": 1,
            "model_timeout": 5,
            "confidence_threshold": 0.5,
            "enable_gpu": False,
        },
    )


@pytest.fixture
def mock_repository() -> MagicMock:
    """Provide a mock implementing the Repository protocol.

    Returns a MagicMock with common repository methods configured.
    """
    repo = MagicMock()
    repo.find_by_id.return_value = None
    repo.find_all.return_value = []
    repo.save.return_value = None
    repo.delete.return_value = True
    return repo
