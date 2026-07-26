from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from app.core.domain.entities.session import Session
from app.application.dto import AnalyzeVideoRequest, SessionResults
from shared.exceptions import VisionAIError
from shared.result import Result


@runtime_checkable
class AnalyzeVideoUseCase(Protocol):
    """Use case protocol for end-to-end video analysis.

    Orchestrates ingestion, detection, and tracking into a single
    executable workflow.
    """

    def execute(self, request: AnalyzeVideoRequest) -> Result[Session, VisionAIError]:
        """Execute the full video analysis pipeline."""
        ...


@runtime_checkable
class GetSessionResultsUseCase(Protocol):
    """Use case protocol for retrieving session analysis results.

    Returns the complete set of detections and tracking data
    for a completed or in-progress session.
    """

    def execute(self, session_id: str) -> Result[SessionResults, VisionAIError]:
        """Retrieve results for the given session."""
        ...


@runtime_checkable
class ManageSessionUseCase(Protocol):
    """Use case protocol for session lifecycle operations.

    Handles starting, pausing, resuming, and cancelling sessions.
    """

    def start(self, session_id: str) -> Result[Session, VisionAIError]:
        """Start a pending session."""
        ...

    def cancel(self, session_id: str) -> Result[Session, VisionAIError]:
        """Cancel an active session."""
        ...

    def get_status(self, session_id: str) -> Result[Session, VisionAIError]:
        """Get the current status of a session."""
        ...
