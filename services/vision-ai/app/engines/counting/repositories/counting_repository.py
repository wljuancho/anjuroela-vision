"""Counting engine repository interface.

Repository interface for persisting counting configuration and results.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..entities.counting import CountingResult, CountingSession, CountingHistory


class ICountingRepository(ABC):
    """Interface for counting data persistence.
    
    Defines the contract for storing and retrieving counting
    configuration, results, and history.
    """
    
    @abstractmethod
    async def save_configuration(
        self, 
        engine_id: str, 
        config: Dict[str, Any]
    ) -> None:
        """Save counting engine configuration.
        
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
        """Get counting engine configuration.
        
        Args:
            engine_id: Identifier of the engine instance
            
        Returns:
            Configuration dictionary or None if not found
        """
        pass
    
    @abstractmethod
    async def save_result(self, result: CountingResult) -> None:
        """Save a counting result.
        
        Args:
            result: Result to save
        """
        pass
    
    @abstractmethod
    async def save_results(self, results: List[CountingResult]) -> None:
        """Save multiple counting results.
        
        Args:
            results: List of results to save
        """
        pass
    
    @abstractmethod
    async def get_result(self, result_id: UUID) -> Optional[CountingResult]:
        """Get a counting result by ID.
        
        Args:
            result_id: Result identifier
            
        Returns:
            Result or None if not found
        """
        pass
    
    @abstractmethod
    async def get_results_by_time_range(
        self, 
        start_time: datetime,
        end_time: datetime,
    ) -> List[CountingResult]:
        """Get results within a time range.
        
        Args:
            start_time: Start of time range
            end_time: End of time range
            
        Returns:
            List of results in the time range
        """
        pass
    
    @abstractmethod
    async def save_history(self, history: CountingHistory) -> None:
        """Save counting history.
        
        Args:
            history: History entry to save
        """
        pass
    
    @abstractmethod
    async def get_history(
        self, 
        category: Optional[str] = None,
        time_range: Optional[Dict[str, Any]] = None,
    ) -> List[CountingHistory]:
        """Get counting history.
        
        Args:
            category: Optional category filter
            time_range: Optional time range filter
            
        Returns:
            List of history entries
        """
        pass
    
    @abstractmethod
    async def save_session(self, session: CountingSession) -> None:
        """Save a counting session.
        
        Args:
            session: Session to save
        """
        pass
    
    @abstractmethod
    async def get_session(
        self, 
        session_id: UUID
    ) -> Optional[CountingSession]:
        """Get a counting session by ID.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session or None if not found
        """
        pass
    
    @abstractmethod
    async def clear_old_data(
        self, 
        older_than_days: int
    ) -> int:
        """Clear old counting data.
        
        Args:
            older_than_days: Delete data older than this
            
        Returns:
            Number of records deleted
        """
        pass
