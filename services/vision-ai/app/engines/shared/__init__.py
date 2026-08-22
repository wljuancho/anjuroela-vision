"""Shared kernel for AI engines.

This module contains base interfaces, DTOs, events, and exceptions
that all engines depend on. Engines must only depend on these shared
kernel interfaces to maintain loose coupling.
"""

from .interfaces import IEngine, IRepository, IController
from .dto import EngineInput, EngineOutput
from .vision_dto import (
    AIPrediction,
    EvidenceReviewState,
    EvidenceSource,
    IdentificationState,
    PhysicalObjectType,
    RecognitionCandidate,
    TemporaryAIResult,
    SupervisorDecision,
    TrainingEvidence,
    VisualCount,
    VisualCountResult,
    VisualEvidence,
    VisualObservation,
)
from .events import EngineEvent, EngineStarted, EngineStopped
from .exceptions import EngineException, EngineNotInitializedException
from .confidence_policy import ConfidencePolicy, identify_candidates

__all__ = [
    "IEngine",
    "IRepository",
    "IController",
    "EngineInput",
    "EngineOutput",
    "PhysicalObjectType",
    "IdentificationState",
    "EvidenceSource",
    "EvidenceReviewState",
    "RecognitionCandidate",
    "VisualEvidence",
    "VisualObservation",
    "AIPrediction",
    "SupervisorDecision",
    "TrainingEvidence",
    "VisualCount",
    "VisualCountResult",
    "TemporaryAIResult",
    "EngineEvent",
    "EngineStarted",
    "EngineStopped",
    "EngineException",
    "EngineNotInitializedException",
    "ConfidencePolicy",
    "identify_candidates",
]
