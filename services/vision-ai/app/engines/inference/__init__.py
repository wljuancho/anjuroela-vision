"""Inference engine module.

This module provides the inference engine contracts and interfaces
for model inference orchestration.
"""

from .contracts import (
    IInferenceEngine,
    InferenceInput,
    InferenceOutput,
    InferenceConfig,
    InferenceStarted,
    InferenceCompleted,
    InferenceFailed,
    ModelLoaded,
    ModelUnloaded,
    ModelLoadFailed,
    InferenceException,
    InferenceModelNotFoundException,
    InferenceModelLoadException,
    InferenceInputException,
    InferenceProcessingException,
    InferenceTimeoutException,
    InferenceGPUException,
    InferenceResourceException,
)
from .entities import InferenceResult, InferenceSession, InferenceStatistics, LoadedModel
from .repositories import IInferenceRepository
from .services import InferenceServiceBase
from .controllers import IInferenceController

__all__ = [
    # Interfaces
    "IInferenceEngine",
    "IInferenceRepository",
    "IInferenceController",
    # DTOs
    "InferenceInput",
    "InferenceOutput",
    "InferenceConfig",
    # Events
    "InferenceStarted",
    "InferenceCompleted",
    "InferenceFailed",
    "ModelLoaded",
    "ModelUnloaded",
    "ModelLoadFailed",
    # Exceptions
    "InferenceException",
    "InferenceModelNotFoundException",
    "InferenceModelLoadException",
    "InferenceInputException",
    "InferenceProcessingException",
    "InferenceTimeoutException",
    "InferenceGPUException",
    "InferenceResourceException",
    # Entities
    "InferenceResult",
    "InferenceSession",
    "InferenceStatistics",
    "LoadedModel",
    # Services
    "InferenceServiceBase",
]
