"""Learning engine service base class.

Base service class for learning engine operations.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ...shared.interfaces import IEngine
from ..contracts.dto.learning_dto import LearningInput, LearningOutput, LearningConfig
from ..contracts.exceptions.learning_exceptions import (
    LearningException,
    LearningProcessingException,
    LearningSessionNotFoundException,
)
from ..entities.learning_entity import LearningResult, LearningSessionEntity


class LearningService:
    """Base service class for learning engines.
    
    Provides common functionality for learning operations while
    delegating specific implementation to derived classes.
    """
    
    def __init__(self, config: Optional[LearningConfig] = None):
        """Initialize the learning service.
        
        Args:
            config: Optional configuration for the service
        """
        self._config = config or LearningConfig()
        self._sessions: Dict[str, LearningSessionEntity] = {}
    
    @property
    def config(self) -> LearningConfig:
        """Get the service configuration."""
        return self._config
    
    async def process(self, input_data: LearningInput) -> LearningOutput:
        """Process learning input and return output.
        
        This method validates input, performs learning, and
        returns the result.
        
        Args:
            input_data: The learning input
            
        Returns:
            The learning output
            
        Raises:
            LearningException: If processing fails
        """
        await self._validate_input(input_data)
        return await self._perform_learning(input_data)
    
    @abstractmethod
    async def _perform_learning(
        self, 
        input_data: LearningInput
    ) -> LearningOutput:
        """Perform the actual learning.
        
        Args:
            input_data: The validated input
            
        Returns:
            The learning output
        """
        pass
    
    async def _validate_input(self, input_data: LearningInput) -> None:
        """Validate the learning input.
        
        Args:
            input_data: The input to validate
            
        Raises:
            LearningException: If validation fails
        """
        if not input_data.training_data:
            raise LearningProcessingException("Training data cannot be empty")
        
        if input_data.learning_rate <= 0:
            raise LearningProcessingException("Learning rate must be positive")
        
        if input_data.epochs <= 0:
            raise LearningProcessingException("Epochs must be positive")
    
    def _get_or_create_session(
        self, 
        session_id: str,
        model_id: str,
    ) -> LearningSessionEntity:
        """Get or create a learning session.
        
        Args:
            session_id: The session identifier
            model_id: The model identifier
            
        Returns:
            The session
        """
        if session_id not in self._sessions:
            self._sessions[session_id] = LearningSessionEntity(
                id=session_id,
                model_id=model_id,
            )
        return self._sessions[session_id]
    
    def _update_session_metrics(
        self,
        session_id: str,
        metrics: Dict[str, float],
        epoch: int,
    ) -> None:
        """Update session metrics.
        
        Args:
            session_id: The session identifier
            metrics: New metrics
            epoch: Current epoch
        """
        if session_id in self._sessions:
            session = self._sessions[session_id]
            session.metrics = metrics
            session.current_epoch = epoch
            session.history.append({
                "epoch": epoch,
                "metrics": metrics,
            })
    
    async def get_session_status(
        self, 
        session_id: str
    ) -> Dict[str, Any]:
        """Get the status of a learning session.
        
        Args:
            session_id: The session identifier
            
        Returns:
            Session status information
        """
        session = self._sessions.get(session_id)
        if not session:
            raise LearningSessionNotFoundException(session_id)
        
        return {
            "session_id": session.id,
            "model_id": session.model_id,
            "status": session.status,
            "current_epoch": session.current_epoch,
            "metrics": session.metrics,
        }
    
    async def pause_learning(self, session_id: str) -> None:
        """Pause a learning session.
        
        Args:
            session_id: The session to pause
        """
        session = self._sessions.get(session_id)
        if session:
            session.status = "paused"
    
    async def resume_learning(self, session_id: str) -> None:
        """Resume a paused learning session.
        
        Args:
            session_id: The session to resume
        """
        session = self._sessions.get(session_id)
        if session and session.status == "paused":
            session.status = "active"
    
    async def get_config(self) -> LearningConfig:
        """Get the current configuration.
        
        Returns:
            Current configuration
        """
        return self._config
    
    async def update_config(self, config: LearningConfig) -> None:
        """Update the service configuration.
        
        Args:
            config: New configuration
        """
        self._config = config
