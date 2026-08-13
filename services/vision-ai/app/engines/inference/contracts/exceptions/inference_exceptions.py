"""Inference engine exceptions.

Exception hierarchy for inference engine errors.
"""

from typing import Any, Dict, Optional

from ....shared.exceptions import EngineException, EngineProcessingException


class InferenceException(EngineException):
    """Base exception for all inference-related errors.
    
    All inference exceptions must extend this class.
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
            error_code=error_code or "INFERENCE_ERROR",
            engine_id=engine_id,
            details=details,
        )


class InferenceModelNotFoundException(InferenceException):
    """Raised when the inference model is not found.
    
    This exception indicates that the specified model file
    does not exist or cannot be loaded.
    """
    
    def __init__(
        self,
        model_name: str,
        model_path: Optional[str] = None,
        engine_id: Optional[str] = None,
    ) -> None:
        details = {"model_name": model_name}
        if model_path:
            details["model_path"] = model_path
        super().__init__(
            message=f"Inference model not found: {model_name}",
            error_code="INFERENCE_MODEL_NOT_FOUND",
            engine_id=engine_id,
            details=details,
        )


class InferenceModelLoadException(InferenceException):
    """Raised when model loading fails.
    
    This exception indicates that the model could not be loaded
    due to format issues, missing files, or resource constraints.
    """
    
    def __init__(
        self,
        model_name: str,
        message: str = "Failed to load model",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=f"{message}: {model_name}",
            error_code="INFERENCE_MODEL_LOAD_ERROR",
            engine_id=engine_id,
            details=details,
        )


class InferenceInputException(InferenceException):
    """Raised when inference input is invalid.
    
    This exception indicates that the provided input data
    is invalid or does not match expected format.
    """
    
    def __init__(
        self,
        message: str = "Invalid inference input",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="INFERENCE_INPUT_ERROR",
            engine_id=engine_id,
            details=details,
        )


class InferenceProcessingException(EngineProcessingException):
    """Raised when inference processing fails.
    
    This exception indicates that an error occurred during
    the inference process.
    """
    
    def __init__(
        self,
        message: str = "Inference processing failed",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="INFERENCE_PROCESSING_ERROR",
            engine_id=engine_id,
            details=details,
        )


class InferenceTimeoutException(InferenceException):
    """Raised when inference times out.
    
    This exception indicates that the inference process
    took longer than the allowed timeout period.
    """
    
    def __init__(
        self,
        timeout_ms: float,
        engine_id: Optional[str] = None,
    ) -> None:
        super().__init__(
            message=f"Inference timed out after {timeout_ms}ms",
            error_code="INFERENCE_TIMEOUT",
            engine_id=engine_id,
            details={"timeout_ms": timeout_ms},
        )


class InferenceGPUException(InferenceException):
    """Raised when GPU-related errors occur.
    
    This exception indicates that there was an error
    related to GPU processing or memory.
    """
    
    def __init__(
        self,
        message: str = "GPU error during inference",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="INFERENCE_GPU_ERROR",
            engine_id=engine_id,
            details=details,
        )


class InferenceResourceException(InferenceException):
    """Raised when resource requirements cannot be met.
    
    This exception indicates that the engine cannot access
    required resources (memory, GPU, etc.).
    """
    
    def __init__(
        self,
        message: str = "Insufficient resources for inference",
        engine_id: Optional[str] = None,
        resource_type: Optional[str] = None,
    ) -> None:
        details = {"resource_type": resource_type} if resource_type else {}
        super().__init__(
            message=message,
            error_code="INFERENCE_RESOURCE_ERROR",
            engine_id=engine_id,
            details=details,
        )
