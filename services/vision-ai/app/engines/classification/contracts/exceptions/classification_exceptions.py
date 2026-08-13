"""Classification engine exceptions.

Exception hierarchy for classification engine errors.
"""

from typing import Any, Dict, Optional

from ....shared.exceptions import EngineException, EngineProcessingException


class ClassificationException(EngineException):
    """Base exception for all classification-related errors.
    
    All classification exceptions must extend this class.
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
            error_code=error_code or "CLASSIFICATION_ERROR",
            engine_id=engine_id,
            details=details,
        )


class ClassificationModelNotFoundException(ClassificationException):
    """Raised when the classification model is not found.
    
    This exception indicates that the specified model file
    does not exist or cannot be loaded.
    """
    
    def __init__(
        self,
        model_path: str,
        engine_id: Optional[str] = None,
    ) -> None:
        super().__init__(
            message=f"Classification model not found: {model_path}",
            error_code="CLASSIFICATION_MODEL_NOT_FOUND",
            engine_id=engine_id,
            details={"model_path": model_path},
        )


class ClassificationInputException(ClassificationException):
    """Raised when classification input is invalid.
    
    This exception indicates that the provided input data
    is invalid or missing required fields.
    """
    
    def __init__(
        self,
        message: str = "Invalid classification input",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="CLASSIFICATION_INPUT_ERROR",
            engine_id=engine_id,
            details=details,
        )


class ClassificationProcessingException(EngineProcessingException):
    """Raised when classification processing fails.
    
    This exception indicates that an error occurred during
    the classification process.
    """
    
    def __init__(
        self,
        message: str = "Classification processing failed",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="CLASSIFICATION_PROCESSING_ERROR",
            engine_id=engine_id,
            details=details,
        )


class ClassificationTimeoutException(ClassificationException):
    """Raised when classification times out.
    
    This exception indicates that the classification process
    took longer than the allowed timeout period.
    """
    
    def __init__(
        self,
        timeout_ms: float,
        engine_id: Optional[str] = None,
    ) -> None:
        super().__init__(
            message=f"Classification timed out after {timeout_ms}ms",
            error_code="CLASSIFICATION_TIMEOUT",
            engine_id=engine_id,
            details={"timeout_ms": timeout_ms},
        )


class ClassificationGPUException(ClassificationException):
    """Raised when GPU-related errors occur.
    
    This exception indicates that there was an error
    related to GPU processing or memory.
    """
    
    def __init__(
        self,
        message: str = "GPU error during classification",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="CLASSIFICATION_GPU_ERROR",
            engine_id=engine_id,
            details=details,
        )
