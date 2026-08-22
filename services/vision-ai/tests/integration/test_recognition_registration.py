"""Recognition must remain optional while being registrable through the root."""

from typing import Any, Dict, List

import pytest

from app.engines.recognition import IRecognitionEngine, RecognitionInput, RecognitionOutput
from app.engines.shared.vision_dto import IdentificationState
from app.runtime.composition import build_composition_root

pytestmark = pytest.mark.integration


class RecognitionStub(IRecognitionEngine):
    async def initialize(self, config: Dict[str, Any]) -> None: pass
    async def start(self) -> None: pass
    async def stop(self) -> None: pass
    async def reset(self) -> None: pass
    async def configure(self, config: Dict[str, Any]) -> None: pass
    @property
    def is_initialized(self) -> bool: return True
    @property
    def is_running(self) -> bool: return True
    @property
    def engine_id(self) -> str: return "recognition-stub-1"
    @property
    def engine_type(self) -> str: return "recognition"
    async def process(self, input_data: RecognitionInput) -> RecognitionOutput: return await self.recognize(input_data)
    async def recognize(self, input_data: RecognitionInput) -> RecognitionOutput:
        return RecognitionOutput(request_id=input_data.request_id, identification_state=IdentificationState.UNKNOWN)
    async def recognize_batch(self, input_data: List[RecognitionInput]) -> List[RecognitionOutput]:
        return [await self.recognize(item) for item in input_data]


def test_composition_root_registers_and_resolves_optional_recognition_engine(test_settings) -> None:
    engine = RecognitionStub()
    root = build_composition_root(settings=test_settings, recognition_engine=engine)

    assert root.registry.resolve("recognition") is engine
    assert root.registry.resolve_by_id(engine.engine_id) is engine
    assert root.container.resolve(IRecognitionEngine) is engine
