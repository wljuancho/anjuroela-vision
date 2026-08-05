"""Training engine exceptions.

Exception hierarchy for training engine operations.
"""

from typing import Any, Dict, Optional


class TrainingException(Exception):
    """Base exception for all training engine errors."""
    
    def __init__(
        self,
        message: str = "Training operation failed",
        error_code: str = "TRAINING_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class TrainingInputException(TrainingException):
    """Exception raised for invalid training inputs."""
    
    def __init__(
        self,
        message: str = "Invalid training input",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="TRAINING_INVALID_INPUT",
            details=details,
        )


class TrainingProcessingException(TrainingException):
    """Exception raised when training processing fails."""
    
    def __init__(
        self,
        message: str = "Training processing failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="TRAINING_PROCESSING_FAILED",
            details=details,
        )


class TrainingConfigException(TrainingException):
    """Exception raised for configuration errors."""
    
    def __init__(
        self,
        message: str = "Invalid training configuration",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="TRAINING_CONFIG_ERROR",
            details=details,
        )


class TrainingTimeoutException(TrainingException):
    """Exception raised when training operations time out."""
    
    def __init__(
        self,
        message: str = "Training operation timed out",
        timeout_seconds: float = 0.0,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.timeout_seconds = timeout_seconds
        super().__init__(
            message=message,
            error_code="TRAINING_TIMEOUT",
            details={**(details or {}), "timeout_seconds": timeout_seconds},
        )


class TrainingJobNotFoundException(TrainingException):
    """Exception raised when a training job is not found."""
    
    def __init__(
        self,
        job_id: str = "",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.job_id = job_id
        super().__init__(
            message=f"Training job not found: {job_id}",
            error_code="TRAINING_JOB_NOT_FOUND",
            details={**(details or {}), "job_id": job_id},
        )


class CheckpointException(TrainingException):
    """Exception raised for checkpoint errors."""
    
    def __init__(
        self,
        message: str = "Checkpoint operation failed",
        checkpoint_path: str = "",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.checkpoint_path = checkpoint_path
        super().__init__(
            message=message,
            error_code="TRAINING_CHECKPOINT_ERROR",
            details={**(details or {}), "checkpoint_path": checkpoint_path},
        )
