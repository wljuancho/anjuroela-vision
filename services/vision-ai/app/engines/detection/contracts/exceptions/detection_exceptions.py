"""Detection engine exceptions.

Exception hierarchy for detection engine errors.
"""

from typing import Any, Dict, Optional

from ....shared.exceptions import EngineException, EngineProcessingException


class DetectionException(EngineException):
    """Base exception for all detection-related errors.
    
    All detection exceptions must extend this class.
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
            error_code=error_code or "DETECTION_ERROR",
            engine_id=engine_id,
            details=details,
        )


class DetectionModelNotFoundException(DetectionException):
    """Raised when the detection model is not found.
    
    This exception indicates that the specified model file
    does not exist or cannot be loaded.
    """
    
    def __init__(
        self,
        model_path: str,
        engine_id: Optional[str] = None,
    ) -> None:
        super().__init__(
            message=f"Detection model not found: {model_path}",
            error_code="DETECTION_MODEL_NOT_FOUND",
            engine_id=engine_id,
            details={"model_path": model_path},
        )


class DetectionInputException(DetectionException):
    """Raised when detection input is invalid.
    
    This exception indicates that the provided input data
    is invalid or missing required fields.
    """
    
    def __init__(
        self,
        message: str = "Invalid detection input",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="DETECTION_INPUT_ERROR",
            engine_id=engine_id,
            details=details,
        )


class DetectionProcessingException(EngineProcessingException):
    """Raised when detection processing fails.
    
    This exception indicates that an error occurred during
    the detection process.
    """
    
    def __init__(
        self,
        message: str = "Detection processing failed",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="DETECTION_PROCESSING_ERROR",
            engine_id=engine_id,
            details=details,
        )


class DetectionTimeoutException(DetectionException):
    """Raised when detection times out.
    
    This exception indicates that the detection process
    took longer than the allowed timeout period.
    """
    
    def __init__(
        self,
        timeout_ms: float,
        engine_id: Optional[str] = None,
    ) -> None:
        super().__init__(
            message=f"Detection timed out after {timeout_ms}ms",
            error_code="DETECTION_TIMEOUT",
            engine_id=engine_id,
            details={"timeout_ms": timeout_ms},
        )


class DetectionGPUException(DetectionException):
    """Raised when GPU-related errors occur.
    
    This exception indicates that there was an error
    related to GPU processing or memory.
    """
    
    def __init__(
        self,
        message: str = "GPU error during detection",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="DETECTION_GPU_ERROR",
            engine_id=engine_id,
            details=details,
        )
