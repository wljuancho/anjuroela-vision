"""Technology-neutral policy for turning ranked candidates into honest states.

Defaults are deliberately conservative and are configuration, not model
assumptions: a candidate needs score >= 0.40, confidence >= 0.80, and a
top-two score gap of at least 0.10.  Products can override all three values
for a validated catalog/model without changing this policy.
"""

from dataclasses import dataclass
from typing import Iterable, Optional

from .vision_dto import IdentificationState, RecognitionCandidate


@dataclass(frozen=True)
class ConfidencePolicy:
    """Classify ranked recognition candidates without model dependencies."""

    minimum_confidence: float = 0.80
    minimum_score: float = 0.40
    minimum_margin: float = 0.10

    def __post_init__(self) -> None:
        for name, value in (
            ("minimum_confidence", self.minimum_confidence),
            ("minimum_score", self.minimum_score),
            ("minimum_margin", self.minimum_margin),
        ):
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0.0 and 1.0")

    def classify(self, candidates: Iterable[RecognitionCandidate]) -> IdentificationState:
        """Return UNKNOWN for no evidence, LOW_CONFIDENCE below gates, else rank state."""
        ranked = sorted(candidates, key=lambda item: (item.score, item.confidence), reverse=True)
        if not ranked:
            return IdentificationState.UNKNOWN
        top = ranked[0]
        if top.score < self.minimum_score or top.confidence < self.minimum_confidence:
            return IdentificationState.LOW_CONFIDENCE
        if len(ranked) > 1 and top.score - ranked[1].score < self.minimum_margin:
            return IdentificationState.UNCONFIRMED
        return IdentificationState.CONFIRMED


def identify_candidates(
    candidates: Iterable[RecognitionCandidate],
    policy: Optional[ConfidencePolicy] = None,
) -> IdentificationState:
    """Convenience entry point using the documented default policy."""
    return (policy or ConfidencePolicy()).classify(candidates)
