"""Learning engine exceptions.

Exception hierarchy for learning engine operations.
"""

from typing import Any, Dict, Optional


class LearningException(Exception):
    """Base exception for all learning engine errors."""
    
    def __init__(
        self,
        message: str = "Learning operation failed",
        error_code: str = "LEARNING_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class LearningInputException(LearningException):
    """Exception raised for invalid learning inputs."""
    
    def __init__(
        self,
        message: str = "Invalid learning input",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="LEARNING_INVALID_INPUT",
            details=details,
        )


class LearningProcessingException(LearningException):
    """Exception raised when learning processing fails."""
    
    def __init__(
        self,
        message: str = "Learning processing failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="LEARNING_PROCESSING_FAILED",
            details=details,
        )


class LearningConfigException(LearningException):
    """Exception raised for configuration errors."""
    
    def __init__(
        self,
        message: str = "Invalid learning configuration",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="LEARNING_CONFIG_ERROR",
            details=details,
        )


class LearningTimeoutException(LearningException):
    """Exception raised when learning operations time out."""
    
    def __init__(
        self,
        message: str = "Learning operation timed out",
        timeout_seconds: float = 0.0,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.timeout_seconds = timeout_seconds
        super().__init__(
            message=message,
            error_code="LEARNING_TIMEOUT",
            details={**(details or {}), "timeout_seconds": timeout_seconds},
        )


class LearningSessionNotFoundException(LearningException):
    """Exception raised when a learning session is not found."""
    
    def __init__(
        self,
        session_id: str = "",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.session_id = session_id
        super().__init__(
            message=f"Learning session not found: {session_id}",
            error_code="LEARNING_SESSION_NOT_FOUND",
            details={**(details or {}), "session_id": session_id},
        )


class LearningRateException(LearningException):
    """Exception raised for invalid learning rates."""
    
    def __init__(
        self,
        learning_rate: float = 0.0,
        message: str = "Invalid learning rate",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.learning_rate = learning_rate
        super().__init__(
            message=message,
            error_code="LEARNING_RATE_ERROR",
            details={**(details or {}), "learning_rate": learning_rate},
        )
