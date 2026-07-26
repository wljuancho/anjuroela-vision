from __future__ import annotations

from typing import Any, Optional


class VisionAIError(Exception):
    """Base exception for all Vision AI domain errors.

    All domain-specific exceptions should inherit from this class.
    Provides structured error information for API responses and logging.
    """

    def __init__(
        self,
        message: str,
        error_code: str = "VISION_AI_ERROR",
        details: Optional[dict[str, Any]] = None,
        cause: Optional[BaseException] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        if cause is not None:
            self.__cause__ = cause

    def to_dict(self) -> dict[str, Any]:
        """Convert exception to dictionary for API responses."""
        result: dict[str, Any] = {
            "error_code": self.error_code,
            "message": self.message,
        }
        if self.details:
            result["details"] = self.details
        return result


class NotFoundError(VisionAIError):
    """Raised when a requested entity or resource cannot be found."""

    def __init__(
        self,
        message: str = "Resource not found",
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        cause: Optional[BaseException] = None,
    ) -> None:
        details: dict[str, Any] = {}
        if entity_type:
            details["entity_type"] = entity_type
        if entity_id:
            details["entity_id"] = entity_id
        super().__init__(
            message=message,
            error_code="NOT_FOUND",
            details=details,
            cause=cause,
        )


class ValidationError(VisionAIError):
    """Raised when input data fails validation rules."""

    def __init__(
        self,
        message: str = "Validation failed",
        field_errors: Optional[dict[str, str]] = None,
        cause: Optional[BaseException] = None,
    ) -> None:
        details: dict[str, Any] = {}
        if field_errors:
            details["field_errors"] = field_errors
        super().__init__(
            message=message,
            error_code="VALIDATION_ERROR",
            details=details,
            cause=cause,
        )


class ConflictError(VisionAIError):
    """Raised when an operation conflicts with the current state."""

    def __init__(
        self,
        message: str = "Operation conflicts with current state",
        conflict_type: Optional[str] = None,
        cause: Optional[BaseException] = None,
    ) -> None:
        details: dict[str, Any] = {}
        if conflict_type:
            details["conflict_type"] = conflict_type
        super().__init__(
            message=message,
            error_code="CONFLICT",
            details=details,
            cause=cause,
        )


class ExternalServiceError(VisionAIError):
    """Raised when an external service call fails."""

    def __init__(
        self,
        message: str = "External service error",
        service_name: Optional[str] = None,
        status_code: Optional[int] = None,
        cause: Optional[BaseException] = None,
    ) -> None:
        details: dict[str, Any] = {}
        if service_name:
            details["service_name"] = service_name
        if status_code:
            details["status_code"] = status_code
        super().__init__(
            message=message,
            error_code="EXTERNAL_SERVICE_ERROR",
            details=details,
            cause=cause,
        )
