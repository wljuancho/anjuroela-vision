"""Typed exceptions for the pipeline runtime."""

from __future__ import annotations

from typing import Any, Optional

from app.runtime.exceptions import InfrastructureError


class PipelineError(InfrastructureError):
    """Base exception for all pipeline runtime errors."""

    def __init__(
        self,
        message: str,
        error_code: str = "PIPELINE_ERROR",
        details: Optional[dict[str, Any]] = None,
        cause: Optional[BaseException] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            cause=cause,
        )


class PipelineBuildError(PipelineError):
    """Raised when a pipeline definition cannot be built."""

    def __init__(
        self,
        message: str,
        step_name: Optional[str] = None,
        cause: Optional[BaseException] = None,
    ) -> None:
        details: dict[str, Any] = {}
        if step_name:
            details["step_name"] = step_name
        super().__init__(
            message=message,
            error_code="PIPELINE_BUILD_ERROR",
            details=details,
            cause=cause,
        )


class PipelineRegistrationError(PipelineError):
    """Raised when a pipeline cannot be registered."""

    def __init__(self, message: str, pipeline_name: Optional[str] = None) -> None:
        details: dict[str, Any] = {}
        if pipeline_name:
            details["pipeline_name"] = pipeline_name
        super().__init__(
            message=message,
            error_code="PIPELINE_REGISTRATION_ERROR",
            details=details,
        )


class PipelineNotFoundError(PipelineError):
    """Raised when a pipeline is requested by an unregistered name."""

    def __init__(self, pipeline_name: str) -> None:
        super().__init__(
            message=f"Pipeline '{pipeline_name}' is not registered",
            error_code="PIPELINE_NOT_FOUND",
            details={"pipeline_name": pipeline_name},
        )


class PipelineRunError(PipelineError):
    """Raised when a pipeline run fails or is cancelled."""

    def __init__(
        self,
        pipeline_name: str,
        step_name: Optional[str] = None,
        reason: str = "pipeline execution failed",
        cause: Optional[BaseException] = None,
    ) -> None:
        details: dict[str, Any] = {"pipeline_name": pipeline_name, "reason": reason}
        if step_name:
            details["step_name"] = step_name
        super().__init__(
            message=f"Pipeline '{pipeline_name}' failed ({reason})",
            error_code="PIPELINE_RUN_ERROR",
            details=details,
            cause=cause,
        )
        self.pipeline_name = pipeline_name
        self.step_name = step_name
        self.reason = reason
