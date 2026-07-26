from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class RequestDTO(BaseModel):
    """Base request data transfer object.

    All incoming request DTOs should inherit from this class.
    Provides a standard request_id for tracing.
    """

    request_id: str = Field(
        default_factory=lambda: str(uuid4()),
        description="Unique request identifier for tracing",
    )


class ResponseDTO(BaseModel):
    """Base response data transfer object.

    All outgoing response DTOs should inherit from this class.
    Includes status and timestamp for consistent API responses.
    """

    status: str = Field(default="success", description="Response status")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Response timestamp",
    )


class ErrorDTO(BaseModel):
    """Base error data transfer object.

    Standardizes error responses across the service.
    Includes error_code for programmatic handling and details for debugging.
    """

    error_code: str = Field(description="Machine-readable error code")
    message: str = Field(description="Human-readable error message")
    details: Optional[dict[str, Any]] = Field(
        default=None,
        description="Additional error details",
    )
    request_id: Optional[str] = Field(
        default=None,
        description="Request ID that caused the error",
    )
