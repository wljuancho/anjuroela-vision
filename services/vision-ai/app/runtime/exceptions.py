"""Typed exceptions for the runtime infrastructure.

All runtime errors derive from a common base so callers can catch
infrastructure failures without coupling to individual classes.
"""

from __future__ import annotations

from typing import Any, Optional

from shared.exceptions import VisionAIError


class InfrastructureError(VisionAIError):
    """Base exception for all runtime infrastructure errors."""

    def __init__(
        self,
        message: str,
        error_code: str = "INFRASTRUCTURE_ERROR",
        details: Optional[dict[str, Any]] = None,
        cause: Optional[BaseException] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            cause=cause,
        )


class ContainerResolutionError(InfrastructureError):
    """Raised when a dependency cannot be resolved from the container."""

    def __init__(
        self,
        message: str,
        abstraction: Optional[type] = None,
        cause: Optional[BaseException] = None,
    ) -> None:
        details: dict[str, Any] = {}
        if abstraction is not None:
            details["abstraction"] = getattr(abstraction, "__name__", str(abstraction))
        super().__init__(
            message=message,
            error_code="CONTAINER_RESOLUTION_ERROR",
            details=details,
            cause=cause,
        )


class CircularDependencyError(ContainerResolutionError):
    """Raised when resolving a dependency forms a cycle."""

    def __init__(self, abstraction: type, chain: Optional[list[str]] = None) -> None:
        super().__init__(
            message=f"Circular dependency detected while resolving '{_type_name(abstraction)}'",
            abstraction=abstraction,
        )
        self.error_code = "CIRCULAR_DEPENDENCY"
        self.chain: list[str] = list(chain or [])


class EngineRegistrationError(InfrastructureError):
    """Raised when an engine cannot be registered in the engine registry."""

    def __init__(
        self,
        message: str,
        engine_type: Optional[str] = None,
        engine_id: Optional[str] = None,
        details: Optional[dict[str, Any]] = None,
    ) -> None:
        merged: dict[str, Any] = dict(details or {})
        if engine_type:
            merged["engine_type"] = engine_type
        if engine_id:
            merged["engine_id"] = engine_id
        super().__init__(
            message=message,
            error_code="ENGINE_REGISTRATION_ERROR",
            details=merged,
        )


class EngineNotFoundError(InfrastructureError):
    """Raised when a requested engine is not registered."""

    def __init__(
        self,
        message: str,
        engine_type: Optional[str] = None,
        engine_id: Optional[str] = None,
    ) -> None:
        details: dict[str, Any] = {}
        if engine_type:
            details["engine_type"] = engine_type
        if engine_id:
            details["engine_id"] = engine_id
        super().__init__(
            message=message,
            error_code="ENGINE_NOT_FOUND",
            details=details,
        )


class CommandNotFoundError(InfrastructureError):
    """Raised when a command is dispatched with no registered handler."""

    def __init__(self, command_type: Optional[type] = None) -> None:
        details: dict[str, Any] = {}
        if command_type is not None:
            details["command_type"] = _type_name(command_type)
        super().__init__(
            message=f"No handler registered for command '{_type_name(command_type)}'",
            error_code="COMMAND_NOT_FOUND",
            details=details,
        )


class EngineLifecycleError(InfrastructureError):
    """Raised when an engine fails during a lifecycle phase."""

    def __init__(
        self,
        phase: str,
        engine_id: str,
        cause: Optional[BaseException] = None,
    ) -> None:
        super().__init__(
            message=f"Engine '{engine_id}' failed during {phase}",
            error_code="ENGINE_LIFECYCLE_ERROR",
            details={"phase": phase, "engine_id": engine_id},
            cause=cause,
        )
        self.phase = phase
        self.engine_id = engine_id


def _type_name(value: Optional[type]) -> str:
    if value is None:
        return "unknown"
    return getattr(value, "__name__", str(value))
