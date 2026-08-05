"""Learning engine interface.

Defines the contract for learning engines that can
adapt models based on new data.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional

from ...shared.interfaces import IEngine
from ..contracts.dto import LearningInput, LearningOutput


class ILearningEngine(IEngine[LearningInput, LearningOutput]):
    """Interface for learning engines.
    
    Learning engines adapt models based on new data and
    feedback to improve performance over time.
    """
    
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
