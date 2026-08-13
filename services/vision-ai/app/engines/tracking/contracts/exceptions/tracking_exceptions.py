"""Tracking engine exceptions.

Exception hierarchy for tracking engine errors.
"""

from typing import Any, Dict, Optional
from uuid import UUID

from ....shared.exceptions import EngineException, EngineProcessingException


class TrackingException(EngineException):
    """Base exception for all tracking-related errors.
    
    All tracking exceptions must extend this class.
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
            error_code=error_code or "TRACKING_ERROR",
            engine_id=engine_id,
            details=details,
        )


class TrackingInputException(TrackingException):
    """Raised when tracking input is invalid.
    
    This exception indicates that the provided input data
    is invalid or missing required fields.
    """
    
    def __init__(
        self,
        message: str = "Invalid tracking input",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="TRACKING_INPUT_ERROR",
            engine_id=engine_id,
            details=details,
        )


class TrackingProcessingException(EngineProcessingException):
    """Raised when tracking processing fails.
    
    This exception indicates that an error occurred during
    the tracking process.
    """
    
    def __init__(
        self,
        message: str = "Tracking processing failed",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="TRACKING_PROCESSING_ERROR",
            engine_id=engine_id,
            details=details,
        )


class TrackNotFoundException(TrackingException):
    """Raised when a track is not found.
    
    This exception indicates that the specified track
    does not exist or has been deleted.
    """
    
    def __init__(
        self,
        track_id: UUID,
        engine_id: Optional[str] = None,
    ) -> None:
        super().__init__(
            message=f"Track not found: {track_id}",
            error_code="TRACK_NOT_FOUND",
            engine_id=engine_id,
            details={"track_id": str(track_id)},
        )


class TrackingTimeoutException(TrackingException):
    """Raised when tracking times out.
    
    This exception indicates that the tracking process
    took longer than the allowed timeout period.
    """
    
    def __init__(
        self,
        timeout_ms: float,
        engine_id: Optional[str] = None,
    ) -> None:
        super().__init__(
            message=f"Tracking timed out after {timeout_ms}ms",
            error_code="TRACKING_TIMEOUT",
            engine_id=engine_id,
            details={"timeout_ms": timeout_ms},
        )


class AssociationException(TrackingException):
    """Raised when object association fails.
    
    This exception indicates that the association algorithm
    encountered an error.
    """
    
    def __init__(
        self,
        message: str = "Object association failed",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="ASSOCIATION_ERROR",
            engine_id=engine_id,
            details=details,
        )
