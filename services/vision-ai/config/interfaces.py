from __future__ import annotations

from typing import Protocol, runtime_checkable

from config.settings import VisionAISettings


@runtime_checkable
class SettingsFactory(Protocol):
    """Protocol for creating VisionAISettings instances.

    Enables dependency injection of configuration, allowing tests
    and different environments to provide custom settings.
    """

    def create(self) -> VisionAISettings:
        """Create and return a configured VisionAISettings instance."""
        ...
