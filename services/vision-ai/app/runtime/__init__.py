"""AI engine infrastructure runtime.

Contains the dependency injection container, engine registry, event and
command buses, and the lifecycle coordinator that connect the AI engines.
"""

from .command_bus import CommandBus, CommandHandler
from .container import Container
from .engine_registry import EngineRegistry, KNOWN_ENGINE_TYPES
from .event_bus import EventBus, MessageRecord
from .exceptions import (
    CircularDependencyError,
    CommandNotFoundError,
    ContainerResolutionError,
    EngineLifecycleError,
    EngineNotFoundError,
    EngineRegistrationError,
    InfrastructureError,
)
from .lifecycle import LifecycleCoordinator, LifecycleResult

__all__ = [
    "CircularDependencyError",
    "CommandBus",
    "CommandHandler",
    "CommandNotFoundError",
    "Container",
    "ContainerResolutionError",
    "EngineLifecycleError",
    "EngineNotFoundError",
    "EngineRegistry",
    "EngineRegistrationError",
    "EventBus",
    "InfrastructureError",
    "KNOWN_ENGINE_TYPES",
    "LifecycleCoordinator",
    "LifecycleResult",
    "MessageRecord",
]
