"""Catalog-based visual recognition contracts."""

from .contracts import (
    IRecognitionEngine,
    RecognitionConfig,
    RecognitionException,
    RecognitionInput,
    RecognitionInputException,
    RecognitionOutput,
)

__all__ = [
    "IRecognitionEngine",
    "RecognitionInput",
    "RecognitionOutput",
    "RecognitionConfig",
    "RecognitionException",
    "RecognitionInputException",
]