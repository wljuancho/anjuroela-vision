"""Learning engine controller interface.

Controller contract for learning operations.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional

from ...shared.interfaces import IController
from ..contracts.dto.learning_dto import LearningInput, LearningOutput


class ILearningController(IController[LearningInput, LearningOutput]):
    """Controller interface for learning operations."""
    
    @abstractmethod
    async def learn(self, input_data: LearningInput) -> LearningOutput:
        """Learn from the provided data.
        
        Args:
            input_data: Learning input containing training data
            
        Returns:
            Learning output with adaptation results
            
        Raises:
            LearningException: If learning fails
        """
        pass
    
    @abstractmethod
    async def adapt_model(
        self, 
        model_id: str,
        feedback: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Adapt a model based on feedback.
        
        Args:
            model_id: The model to adapt
            feedback: Feedback data
            
        Returns:
            Adaptation results
        """
        pass
    
    @abstractmethod
    async def get_learning_status(
        self, 
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get the learning status.
        
        Args:
            session_id: Optional session identifier
            
        Returns:
            Learning status information
        """
        pass
    
    @abstractmethod
    async def pause_learning(self, session_id: str) -> None:
        """Pause a learning session.
        
        Args:
            session_id: The session to pause
        """
        pass
    
    @abstractmethod
    async def resume_learning(self, session_id: str) -> None:
        """Resume a paused learning session.
        
        Args:
            session_id: The session to resume
        """
        pass
    
    @abstractmethod
    async def get_learning_history(
        self, 
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get the learning history.
        
        Args:
            limit: Maximum number of entries
            
        Returns:
            List of learning history entries
        """
        pass
    
    @abstractmethod
    async def evaluate_performance(
        self, 
        model_id: str,
        test_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Evaluate model performance.
        
        Args:
            model_id: The model to evaluate
            test_data: Optional test data
            
        Returns:
            Performance metrics
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> Dict[str, Any]:
        """Perform a health check on the learning engine.
        
        Returns:
            Health check results
        """
        pass
