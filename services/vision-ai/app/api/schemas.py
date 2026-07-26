from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class BaseRequestSchema(BaseModel):
    """Base schema for API request bodies.

    Provides a standard request_id for tracing requests through the system.
    Extend this for specific endpoint request payloads.
    """

    request_id: str = Field(
        default_factory=lambda: str(uuid4()),
        description="Unique request identifier for tracing",
    )

    model_config = {"json_schema_extra": {"examples": [{"request_id": "550e8400-e29b-41d4-a716-446655440000"}]}}


class BaseResponseSchema(BaseModel):
    """Base schema for API response bodies.

    Includes status and timestamp for consistent API responses.
    Extend this for specific endpoint response payloads.
    """

    status: str = Field(default="success", description="Response status")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Response timestamp",
    )

    model_config = {"json_schema_extra": {"examples": [{"status": "success", "timestamp": "2024-01-01T00:00:00Z"}]}}


class ErrorResponseSchema(BaseModel):
    """Schema for error responses.

    Standardizes error output across all API endpoints.
    Non-null error_code and message are always present.
    """

    error_code: str = Field(description="Machine-readable error code")
    message: str = Field(description="Human-readable error message")
    details: Optional[dict[str, Any]] = Field(
        default=None,
        description="Additional error context",
    )
    request_id: Optional[str] = Field(
        default=None,
        description="Request ID that caused the error",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "error_code": "NOT_FOUND",
                    "message": "Detection not found",
                    "details": {"entity_type": "Detection", "entity_id": "123"},
                    "request_id": "550e8400-e29b-41d4-a716-446655440000",
                }
            ]
        }
    }
