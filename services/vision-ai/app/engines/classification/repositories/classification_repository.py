"""Classification engine repository interface.

Repository interface for persisting classification configuration and results.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..entities.classification import ClassificationResult, ClassificationSession, ClassificationStatistics


class IClassificationRepository(ABC):
    """Interface for classification data persistence.
    
    Defines the contract for storing and retrieving classification
    configuration, results, and statistics.
    """
    
    @abstractmethod
    async def save_configuration(
        self, 
        engine_id: str, 
        config: Dict[str, Any]
    ) -> None:
        """Save classification engine configuration.
        
        Args:
            engine_id: Identifier of the engine instance
            config: Configuration to save
        """
        pass
    
    @abstractmethod
    async def get_configuration(
        self, 
        engine_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get classification engine configuration.
        
        Args:
            engine_id: Identifier of the engine instance
            
        Returns:
            Configuration dictionary or None if not found
        """
        pass
    
    @abstractmethod
    async def save_result(self, result: ClassificationResult) -> None:
        """Save a classification result.
        
        Args:
            result: Result to save
        """
        pass
    
    @abstractmethod
    async def save_results(self, results: List[ClassificationResult]) -> None:
        """Save multiple classification results.
        
        Args:
            results: List of results to save
        """
        pass
    
    @abstractmethod
    async def get_result(self, result_id: UUID) -> Optional[ClassificationResult]:
        """Get a classification result by ID.
        
        Args:
            result_id: Result identifier
            
        Returns:
            Result or None if not found
        """
        pass
    
    @abstractmethod
    async def get_results_by_image(
        self, 
        image_id: UUID
    ) -> List[ClassificationResult]:
        """Get all results for a specific image.
        
        Args:
            image_id: Image identifier
            
        Returns:
            List of results for the image
        """
        pass
    
    @abstractmethod
    async def save_session(self, session: ClassificationSession) -> None:
        """Save a classification session.
        
        Args:
            session: Session to save
        """
        pass
    
    @abstractmethod
    async def get_session(
        self, 
        session_id: UUID
    ) -> Optional[ClassificationSession]:
        """Get a classification session by ID.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session or None if not found
        """
        pass
    
    @abstractmethod
    async def get_statistics(
        self, 
        engine_id: str,
        time_range: Optional[Dict[str, Any]] = None,
    ) -> ClassificationStatistics:
        """Get classification statistics.
        
        Args:
            engine_id: Engine identifier
            time_range: Optional time range filter
            
        Returns:
            Classification statistics
        """
        pass
    
    @abstractmethod
    async def clear_old_results(
        self, 
        older_than_days: int
    ) -> int:
        """Clear old classification results.
        
        Args:
            older_than_days: Delete results older than this
            
        Returns:
            Number of results deleted
        """
        pass
