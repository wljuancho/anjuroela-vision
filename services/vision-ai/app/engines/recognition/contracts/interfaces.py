"""Interface for catalog-based visual recognition engines."""

from abc import abstractmethod
from typing import List

from ...shared.interfaces import IEngine
from .dto import RecognitionInput, RecognitionOutput


class IRecognitionEngine(IEngine[RecognitionInput, RecognitionOutput]):
    """Resolve detected visual regions against a product catalog."""

    @abstractmethod
    async def recognize(self, input_data: RecognitionInput) -> RecognitionOutput:
        """Return ranked catalog candidates without inventing identity."""
        pass

    @abstractmethod
    async def recognize_batch(
        self,
        input_data: List[RecognitionInput],
    ) -> List[RecognitionOutput]:
        """Recognize multiple regions using the same catalog contract."""
        pass