"""Exceptions for catalog-based visual recognition."""

from typing import Any, Dict, Optional

from ...shared.exceptions import EngineException


class RecognitionException(EngineException):
    """Base exception for recognition contract failures."""

    def __init__(
        self,
        message: str,
        error_code: str = "RECOGNITION_ERROR",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code=error_code,
            engine_id=engine_id,
            details=details,
        )


class RecognitionInputException(RecognitionException):
    """Raised when recognition input parameters are invalid."""

    def __init__(
        self,
        message: str = "Invalid recognition input",
        engine_id: Optional[str] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="RECOGNITION_INPUT_ERROR",
            engine_id=engine_id,
        )