"""Catalog adapter with a dependency-free vector-search baseline."""

from dataclasses import dataclass, field
from math import sqrt
from typing import Any, Dict, List, Sequence

from app.engines.shared.vision_dto import RecognitionCandidate


@dataclass(frozen=True)
class CatalogVisualEntry:
    """Versioned visual representation for one catalog reference."""

    reference_id: str
    vector: Sequence[float]
    catalog_version: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class InMemoryVisualCatalog:
    """Small baseline adapter mirroring a future vector-store port."""

    def __init__(self) -> None:
        self._entries: Dict[tuple[str, str], CatalogVisualEntry] = {}

    def upsert(self, entry: CatalogVisualEntry) -> None:
        """Insert or replace a reference representation by version."""
        if not entry.reference_id:
            raise ValueError("reference_id must not be empty")
        if not entry.catalog_version:
            raise ValueError("catalog_version must not be empty")
        if not entry.vector:
            raise ValueError("vector must not be empty")
        self._entries[(entry.catalog_version, entry.reference_id)] = entry

    def search(
        self,
        vector: Sequence[float],
        catalog_version: str,
        top_k: int = 5,
    ) -> List[RecognitionCandidate]:
        """Return cosine-ranked candidates for one catalog version."""
        if not vector:
            raise ValueError("vector must not be empty")
        if top_k < 1:
            raise ValueError("top_k must be at least 1")

        candidates = [
            RecognitionCandidate(
                reference_id=entry.reference_id,
                score=self._cosine_similarity(vector, entry.vector),
                confidence=self._cosine_similarity(vector, entry.vector),
                evidence=[f"catalog:{catalog_version}"],
            )
            for entry in self._entries.values()
            if entry.catalog_version == catalog_version
        ]
        return sorted(
            candidates,
            key=lambda candidate: (-candidate.score, candidate.reference_id),
        )[:top_k]

    @staticmethod
    def _cosine_similarity(left: Sequence[float], right: Sequence[float]) -> float:
        if len(left) != len(right):
            raise ValueError("vectors must have the same dimension")
        left_norm = sqrt(sum(value * value for value in left))
        right_norm = sqrt(sum(value * value for value in right))
        if left_norm == 0.0 or right_norm == 0.0:
            return 0.0
        return sum(a * b for a, b in zip(left, right)) / (left_norm * right_norm)