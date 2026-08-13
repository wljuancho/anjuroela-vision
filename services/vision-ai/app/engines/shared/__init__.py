"""Shared kernel for AI engines.

This module contains base interfaces, DTOs, events, and exceptions
that all engines depend on. Engines must only depend on these shared
kernel interfaces to maintain loose coupling.
"""

from .interfaces import IEngine, IRepository, IController
from .dto import EngineInput, EngineOutput
from .events import EngineEvent, EngineStarted, EngineStopped
from .exceptions import EngineException, EngineNotInitializedException

__all__ = [
    "IEngine",
    "IRepository",
    "IController",
    "EngineInput",
    "EngineOutput",
    "EngineEvent",
    "EngineStarted",
    "EngineStopped",
    "EngineException",
    "EngineNotInitializedException",
]
