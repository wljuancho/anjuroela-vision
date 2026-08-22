"""DTOs for catalog-based visual recognition."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ...shared.dto import EngineInput, EngineOutput, FrameReference
from ...shared.vision_dto import (
    IdentificationState,
    PhysicalObjectType,
    RecognitionCandidate,
)


@dataclass(frozen=True)
class RecognitionInput(EngineInput):
    """A visual region to resolve against a versioned catalog."""

    frame: FrameReference = field(default_factory=FrameReference)
    catalog_version: str = ""
    top_k: int = 5
    confidence_threshold: float = 0.5
    physical_type: Optional[PhysicalObjectType] = None
    region_of_interest: Optional[Dict[str, float]] = None


@dataclass(frozen=True)
class RecognitionOutput(EngineOutput):
    """Ranked candidates with an explicit identification state."""

    candidates: List[RecognitionCandidate] = field(default_factory=list)
    identification_state: IdentificationState = IdentificationState.UNKNOWN
    physical_type: Optional[PhysicalObjectType] = None
    catalog_version: str = ""


@dataclass(frozen=True)
class RecognitionConfig:
    """Runtime-neutral recognition configuration."""

    top_k: int = 5
    confidence_threshold: float = 0.5
    catalog_version: str = ""