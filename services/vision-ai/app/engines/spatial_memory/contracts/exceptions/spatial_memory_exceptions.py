"""Spatial memory engine exceptions.

Exception hierarchy for spatial memory engine errors.
"""

from typing import Any, Dict, Optional
from uuid import UUID

from ....shared.exceptions import EngineException, EngineProcessingException


class SpatialMemoryException(EngineException):
    """Base exception for all spatial memory-related errors.
    
    All spatial memory exceptions must extend this class.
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
            error_code=error_code or "SPATIAL_MEMORY_ERROR",
            engine_id=engine_id,
            details=details,
        )


class SpatialMemoryInputException(SpatialMemoryException):
    """Raised when spatial memory input is invalid.
    
    This exception indicates that the provided input data
    is invalid or missing required fields.
    """
    
    def __init__(
        self,
        message: str = "Invalid spatial memory input",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="SPATIAL_MEMORY_INPUT_ERROR",
            engine_id=engine_id,
            details=details,
        )


class SpatialMemoryProcessingException(EngineProcessingException):
    """Raised when spatial memory processing fails.
    
    This exception indicates that an error occurred during
    the spatial memory processing.
    """
    
    def __init__(
        self,
        message: str = "Spatial memory processing failed",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="SPATIAL_MEMORY_PROCESSING_ERROR",
            engine_id=engine_id,
            details=details,
        )


class ZoneNotFoundException(SpatialMemoryException):
    """Raised when a zone is not found.
    
    This exception indicates that the specified zone
    does not exist or has been removed.
    """
    
    def __init__(
        self,
        zone_id: UUID,
        engine_id: Optional[str] = None,
    ) -> None:
        super().__init__(
            message=f"Zone not found: {zone_id}",
            error_code="ZONE_NOT_FOUND",
            engine_id=engine_id,
            details={"zone_id": str(zone_id)},
        )


class ZoneDefinitionException(SpatialMemoryException):
    """Raised when zone definition is invalid.
    
    This exception indicates that the zone boundaries
    or configuration are invalid.
    """
    
    def __init__(
        self,
        message: str = "Invalid zone definition",
        engine_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="ZONE_DEFINITION_ERROR",
            engine_id=engine_id,
            details=details,
        )


class SpatialMemoryTimeoutException(SpatialMemoryException):
    """Raised when spatial memory processing times out.
    
    This exception indicates that the processing took
    longer than the allowed timeout period.
    """
    
    def __init__(
        self,
        timeout_ms: float,
        engine_id: Optional[str] = None,
    ) -> None:
        super().__init__(
            message=f"Spatial memory processing timed out after {timeout_ms}ms",
            error_code="SPATIAL_MEMORY_TIMEOUT",
            engine_id=engine_id,
            details={"timeout_ms": timeout_ms},
        )
