"""Base exception classes for AI engines.

All engine exceptions must extend these base classes to enable
consistent error handling across all engines.
"""

from typing import Any, Dict, Optional


class EngineException(Exception):
    """Base exception for all engine-related errors.
    
    All engine exceptions must extend this class. Provides
    structured error information for debugging and handling.
    
    Attributes:
        message: Human-readable error message
        error_code: Optional error code for programmatic handling
        engine_id: Identifier of the engine where the error occurred
        details: Additional error details
    """
    
    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.engine_id = engine_id
        self.details = details or {}


class EngineNotInitializedException(EngineException):
    """Raised when an operation requires an initialized engine.
    
    This exception indicates that the engine has not been properly
    initialized before an operation was attempted.
    """
    
    def __init__(
        self,
        engine_id: Optional[str] = None,
        message: str = "Engine is not initialized",
    ) -> None:
        super().__init__(
            message=message,
            error_code="ENGINE_NOT_INITIALIZED",
            engine_id=engine_id,
        )


class EngineNotStartedException(EngineException):
    """Raised when an operation requires a running engine.
    
    This exception indicates that the engine has not been started
    before an operation was attempted.
    """
    
    def __init__(
        self,
        engine_id: Optional[str] = None,
        message: str = "Engine is not started",
    ) -> None:
        super().__init__(
            message=message,
            error_code="ENGINE_NOT_STARTED",
            engine_id=engine_id,
        )


class EngineConfigurationException(EngineException):
    """Raised when engine configuration is invalid.
    
    This exception indicates that the provided configuration
    is invalid or missing required values.
    """
    
    def __init__(
        self,
        message: str = "Invalid engine configuration",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="ENGINE_CONFIGURATION_ERROR",
            engine_id=engine_id,
            details=details,
        )


class EngineProcessingException(EngineException):
    """Raised when engine processing fails.
    
    This exception indicates that an error occurred during
    input processing.
    """
    
    def __init__(
        self,
        message: str = "Engine processing failed",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="ENGINE_PROCESSING_ERROR",
            engine_id=engine_id,
            details=details,
        )


class EngineTimeoutException(EngineException):
    """Raised when an engine operation times out.
    
    This exception indicates that an operation took longer
    than the allowed timeout period.
    """
    
    def __init__(
        self,
        message: str = "Engine operation timed out",
        engine_id: Optional[str] = None,
        timeout_ms: Optional[float] = None,
    ) -> None:
        details = {"timeout_ms": timeout_ms} if timeout_ms else {}
        super().__init__(
            message=message,
            error_code="ENGINE_TIMEOUT",
            engine_id=engine_id,
            details=details,
        )


class EngineResourceException(EngineException):
    """Raised when engine resource requirements cannot be met.
    
    This exception indicates that the engine cannot access
    required resources (memory, GPU, etc.).
    """
    
    def __init__(
        self,
        message: str = "Engine resource requirement not met",
        engine_id: Optional[str] = None,
        resource_type: Optional[str] = None,
    ) -> None:
        details = {"resource_type": resource_type} if resource_type else {}
        super().__init__(
            message=message,
            error_code="ENGINE_RESOURCE_ERROR",
            engine_id=engine_id,
            details=details,
        )
