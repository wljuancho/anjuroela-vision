"""Counting engine exceptions.

Exception hierarchy for counting engine errors.
"""

from typing import Any, Dict, Optional

from ....shared.exceptions import EngineException, EngineProcessingException


class CountingException(EngineException):
    """Base exception for all counting-related errors.
    
    All counting exceptions must extend this class.
    """
    
    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code=error_code or "COUNTING_ERROR",
            engine_id=engine_id,
            details=details,
        )


class CountingInputException(CountingException):
    """Raised when counting input is invalid.
    
    This exception indicates that the provided input data
    is invalid or missing required fields.
    """
    
    def __init__(
        self,
        message: str = "Invalid counting input",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="COUNTING_INPUT_ERROR",
            engine_id=engine_id,
            details=details,
        )


class CountingProcessingException(EngineProcessingException):
    """Raised when counting processing fails.
    
    This exception indicates that an error occurred during
    the counting process.
    """
    
    def __init__(
        self,
        message: str = "Counting processing failed",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="COUNTING_PROCESSING_ERROR",
            engine_id=engine_id,
            details=details,
        )


class CountingCriteriaException(CountingException):
    """Raised when counting criteria is invalid.
    
    This exception indicates that the provided counting criteria
    (category field, filters, etc.) are invalid.
    """
    
    def __init__(
        self,
        message: str = "Invalid counting criteria",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="COUNTING_CRITERIA_ERROR",
            engine_id=engine_id,
            details=details,
        )


class CountingThresholdException(CountingException):
    """Raised when threshold configuration is invalid.
    
    This exception indicates that the threshold value
    or type is invalid.
    """
    
    def __init__(
        self,
        message: str = "Invalid threshold configuration",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="COUNTING_THRESHOLD_ERROR",
            engine_id=engine_id,
            details=details,
        )


class CountingTimeoutException(CountingException):
    """Raised when counting times out.
    
    This exception indicates that the counting process
    took longer than the allowed timeout period.
    """
    
    def __init__(
        self,
        timeout_ms: float,
        engine_id: Optional[str] = None,
    ) -> None:
        super().__init__(
            message=f"Counting timed out after {timeout_ms}ms",
            error_code="COUNTING_TIMEOUT",
            engine_id=engine_id,
            details={"timeout_ms": timeout_ms},
        )
