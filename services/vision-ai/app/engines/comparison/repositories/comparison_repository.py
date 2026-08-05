"""Comparison engine repository interface.

Repository contract for comparison operations.
"""

from abc import abstractmethod
from typing import List, Optional
from uuid import UUID

from ...shared.interfaces import IRepository
from ..entities.comparison_entity import ComparisonResult, ComparisonSession


class IComparisonRepository(IRepository[ComparisonResult]):
    """Repository interface for comparison results."""
    
    @abstractmethod
    async def save_comparison_result(
        self, 
        result: ComparisonResult
    ) -> ComparisonResult:
        """Save a comparison result.
        
        Args:
            result: The comparison result to save
            
        Returns:
            The saved comparison result
        """
        pass
    
    @abstractmethod
    async def get_comparison_by_id(
        self, 
        comparison_id: UUID
    ) -> Optional[ComparisonResult]:
        """Get a comparison result by ID.
        
        Args:
            comparison_id: The comparison result identifier
            
        Returns:
            The comparison result if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def get_comparisons_by_source(
        self, 
        source_id: UUID,
        limit: int = 100,
    ) -> List[ComparisonResult]:
        """Get all comparisons for a source image.
        
        Args:
            source_id: The source image identifier
            limit: Maximum number of results
            
        Returns:
            List of comparison results
        """
        pass
    
    @abstractmethod
    async def get_comparisons_by_target(
        self, 
        target_id: UUID,
        limit: int = 100,
    ) -> List[ComparisonResult]:
        """Get all comparisons for a target image.
        
        Args:
            target_id: The target image identifier
            limit: Maximum number of results
            
        Returns:
            List of comparison results
        """
        pass
    
    @abstractmethod
    async def get_recent_comparisons(
        self, 
        limit: int = 100
    ) -> List[ComparisonResult]:
        """Get recent comparison results.
        
        Args:
            limit: Maximum number of results
            
        Returns:
            List of recent comparison results
        """
        pass
    
    @abstractmethod
    async def get_changes_detected(
        self, 
        threshold: float = 0.8,
        limit: int = 100,
    ) -> List[ComparisonResult]:
        """Get comparisons where changes were detected.
        
        Args:
            threshold: Similarity threshold
            limit: Maximum number of results
            
        Returns:
            List of comparison results with changes
        """
        pass
    
    @abstractmethod
    async def create_session(
        self, 
        name: str,
        threshold: float = 0.8,
    ) -> ComparisonSession:
        """Create a new comparison session.
        
        Args:
            name: Session name
            threshold: Similarity threshold
            
        Returns:
            The created comparison session
        """
        pass
    
    @abstractmethod
    async def get_session(
        self, 
        session_id: UUID
    ) -> Optional[ComparisonSession]:
        """Get a comparison session by ID.
        
        Args:
            session_id: The session identifier
            
        Returns:
            The comparison session if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def delete_comparison(
        self, 
        comparison_id: UUID
    ) -> bool:
        """Delete a comparison result.
        
        Args:
            comparison_id: The comparison result identifier
            
        Returns:
            True if deleted, False otherwise
        """
        pass
