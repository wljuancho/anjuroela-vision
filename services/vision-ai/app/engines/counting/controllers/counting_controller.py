"""Counting engine controller interface.

Controller interface for orchestrating counting operations.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..contracts.dto import CountingInput, CountingOutput
from ..entities.counting import CountingSession


class ICountingController(ABC):
    """Interface for counting engine controllers.
    
    Controllers orchestrate counting workflows, coordinating
    between engines, repositories, and event publishing.
    """
    
    @abstractmethod
    async def start_session(
        self, 
        config: Optional[Dict[str, Any]] = None,
    ) -> UUID:
        """Start a new counting session.
        
        Args:
            config: Optional configuration overrides
            
        Returns:
            Session identifier
        """
        pass
    
    @abstractmethod
    async def end_session(self, session_id: UUID) -> None:
        """End a counting session.
        
        Args:
            session_id: Session to end
        """
        pass
    
    @abstractmethod
    async def count_objects(
        self, 
        session_id: UUID,
        input_data: CountingInput,
    ) -> CountingOutput:
        """Count objects within a session.
        
        Args:
            session_id: Active session identifier
            input_data: Objects to count
            
        Returns:
            Counting results
        """
        pass
    
    @abstractmethod
    async def count_by_category(
        self, 
        session_id: UUID,
        input_data: CountingInput,
        category_field: str,
    ) -> Dict[str, int]:
        """Count objects by category within a session.
        
        Args:
            session_id: Active session identifier
            input_data: Objects to count
            category_field: Field to group by
            
        Returns:
            Counts by category
        """
        pass
    
    @abstractmethod
    async def get_session_status(
        self, 
        session_id: UUID
    ) -> Optional[CountingSession]:
        """Get status of a counting session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session information or None if not found
        """
        pass
    
    @abstractmethod
    async def get_session_results(
        self, 
        session_id: UUID
    ) -> Dict[str, Any]:
        """Get aggregated results for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Aggregated session results
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> Dict[str, bool]:
        """Check health of all counting components.
        
        Returns:
            Health status of each component
        """
        pass
