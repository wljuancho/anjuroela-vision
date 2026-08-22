"""Contract tests for catalog-based recognition without a model runtime."""

from typing import Any, Dict, List

import pytest

from app.engines import IRecognitionEngine
from app.engines.recognition.contracts.dto import RecognitionInput, RecognitionOutput
from app.engines.shared.vision_dto import (
    IdentificationState,
    RecognitionCandidate,
)

pytestmark = pytest.mark.unit


class FakeRecognitionEngine(IRecognitionEngine):
    def __init__(self) -> None:
        self._initialized = False
        self._running = False

    async def initialize(self, config: Dict[str, Any]) -> None:
        self._initialized = True

    async def start(self) -> None:
        self._running = True

    async def stop(self) -> None:
        self._running = False

    async def reset(self) -> None:
        pass

    async def configure(self, config: Dict[str, Any]) -> None:
        pass

    async def process(self, input_data: RecognitionInput) -> RecognitionOutput:
        return await self.recognize(input_data)

    @property
    def is_initialized(self) -> bool:
        return self._initialized

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def engine_id(self) -> str:
        return "fake-recognition-1"

    @property
    def engine_type(self) -> str:
        return "recognition"

    async def recognize(self, input_data: RecognitionInput) -> RecognitionOutput:
        return RecognitionOutput(
            request_id=input_data.request_id,
            candidates=[],
            identification_state=IdentificationState.UNKNOWN,
            catalog_version=input_data.catalog_version,
        )

    async def recognize_batch(
        self,
        input_data: List[RecognitionInput],
    ) -> List[RecognitionOutput]:
        return [await self.recognize(item) for item in input_data]


def test_fake_engine_satisfies_recognition_contract() -> None:
    assert isinstance(FakeRecognitionEngine(), IRecognitionEngine)


@pytest.mark.asyncio
async def test_recognition_can_return_unknown_without_inventing_a_reference() -> None:
    output = await FakeRecognitionEngine().recognize(
        RecognitionInput(catalog_version="catalog-v1", top_k=3)
    )

    assert output.identification_state is IdentificationState.UNKNOWN
    assert output.candidates == []
    assert output.catalog_version == "catalog-v1"


def test_candidates_preserve_top_k_metadata() -> None:
    candidate = RecognitionCandidate(
        reference_id="REF-001",
        score=0.48,
        confidence=0.48,
        evidence=["frame-1"],
    )

    assert candidate.reference_id == "REF-001"
    assert candidate.score == 0.48
    assert candidate.evidence == ["frame-1"]