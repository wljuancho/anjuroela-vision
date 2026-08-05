"""Learning engine repository interface.

Repository contract for learning operations.
"""

from abc import abstractmethod
from typing import Dict, List, Optional
from uuid import UUID

from ...shared.interfaces import IRepository
from ..entities.learning_entity import LearningResult, LearningSessionEntity


class ILearningRepository(IRepository[LearningResult]):
    """Repository interface for learning results and sessions."""
    
    @abstractmethod
    async def save_learning_result(
        self, 
        result: LearningResult
    ) -> LearningResult:
        """Save a learning result.
        
        Args:
            result: The result to save
            
        Returns:
            The saved result
        """
        pass
    
    @abstractmethod
    async def get_result_by_id(
        self, 
        result_id: UUID
    ) -> Optional[LearningResult]:
        """Get a learning result by ID.
        
        Args:
            result_id: The result identifier
            
        Returns:
            The result if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def get_results_by_session(
        self, 
        session_id: str,
        limit: int = 100,
    ) -> List[LearningResult]:
        """Get all results for a learning session.
        
        Args:
            session_id: The session identifier
            limit: Maximum number of results
            
        Returns:
            List of results
        """
        pass
    
    @abstractmethod
    async def get_results_by_model(
        self, 
        model_id: str,
        limit: int = 100,
    ) -> List[LearningResult]:
        """Get all results for a model.
        
        Args:
            model_id: The model identifier
            limit: Maximum number of results
            
        Returns:
            List of results
        """
        pass
    
    @abstractmethod
    async def create_session(
        self, 
        session_id: str,
        model_id: str,
    ) -> LearningSessionEntity:
        """Create a new learning session.
        
        Args:
            session_id: Unique session identifier
            model_id: The model to adapt
            
        Returns:
            The created session
        """
        pass
    
    @abstractmethod
    async def get_session(
        self, 
        session_id: str
    ) -> Optional[LearningSessionEntity]:
        """Get a learning session by ID.
        
        Args:
            session_id: The session identifier
            
        Returns:
            The session if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def update_session(
        self, 
        session: LearningSessionEntity
    ) -> LearningSessionEntity:
        """Update a learning session.
        
        Args:
            session: The session to update
            
        Returns:
            The updated session
        """
        pass
    
    @abstractmethod
    async def delete_session(
        self, 
        session_id: str
    ) -> bool:
        """Delete a learning session.
        
        Args:
            session_id: The session identifier
            
        Returns:
            True if deleted, False otherwise
        """
        pass
    
    @abstractmethod
    async def get_recent_sessions(
        self, 
        limit: int = 100
    ) -> List[LearningSessionEntity]:
        """Get recent learning sessions.
        
        Args:
            limit: Maximum number of results
            
        Returns:
            List of recent sessions
        """
        pass
