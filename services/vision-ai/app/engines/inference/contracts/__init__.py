"""Inference engine contracts.

This module contains all contracts for the inference engine,
including interfaces, DTOs, events, and exceptions.
"""

from .interfaces import IInferenceEngine
from .dto import InferenceInput, InferenceOutput, InferenceConfig
from .events import (
    InferenceStarted,
    InferenceCompleted,
    InferenceFailed,
    ModelLoaded,
    ModelUnloaded,
    ModelLoadFailed,
)
from .exceptions import (
    InferenceException,
    InferenceModelNotFoundException,
    InferenceModelLoadException,
    InferenceInputException,
    InferenceProcessingException,
    InferenceTimeoutException,
    InferenceGPUException,
    InferenceResourceException,
)

__all__ = [
    "IInferenceEngine",
    "InferenceInput",
    "InferenceOutput",
    "InferenceConfig",
    "InferenceStarted",
    "InferenceCompleted",
    "InferenceFailed",
    "ModelLoaded",
    "ModelUnloaded",
    "ModelLoadFailed",
    "InferenceException",
    "InferenceModelNotFoundException",
    "InferenceModelLoadException",
    "InferenceInputException",
    "InferenceProcessingException",
    "InferenceTimeoutException",
    "InferenceGPUException",
    "InferenceResourceException",
]
