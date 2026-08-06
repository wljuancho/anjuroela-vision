"""Pipeline registry.

Stores ``PipelineDefinition`` objects by name and resolves them for the
manager. Duplicate names are rejected at registration time and unknown
names raise a typed not-found error at resolution time.
"""

from __future__ import annotations

from typing import Dict, Tuple

from .builder import PipelineDefinition
from .exceptions import PipelineNotFoundError, PipelineRegistrationError


class PipelineRegistry:
    """Registry of named pipeline definitions."""

    def __init__(self) -> None:
        self._pipelines: Dict[str, PipelineDefinition] = {}

    def register(self, definition: PipelineDefinition) -> None:
        """Register a pipeline definition under its name.

        Args:
            definition: The pipeline definition to register.

        Raises:
            PipelineRegistrationError: If a pipeline with the same name exists.
        """
        if definition.name in self._pipelines:
            raise PipelineRegistrationError(
                f"A pipeline named '{definition.name}' is already registered",
                pipeline_name=definition.name,
            )
        self._pipelines[definition.name] = definition

    def resolve(self, name: str) -> PipelineDefinition:
        """Resolve a pipeline definition by name.

        Args:
            name: Registered pipeline name.

        Returns:
            The matching pipeline definition.

        Raises:
            PipelineNotFoundError: If no pipeline is registered under the name.
        """
        definition = self._pipelines.get(name)
        if definition is None:
            raise PipelineNotFoundError(name)
        return definition

    def names(self) -> Tuple[str, ...]:
        """Return all registered pipeline names."""
        return tuple(sorted(self._pipelines))

    def __contains__(self, name: str) -> bool:
        return name in self._pipelines
