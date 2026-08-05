"""Counting engine service base class.

Base service class for counting engine operations.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..contracts.interfaces.counting_engine import ICountingEngine
from ..contracts.dto import CountingInput, CountingOutput, CountingConfig
from ..repositories.counting_repository import ICountingRepository


class CountingServiceBase(ABC):
    """Base class for counting engine services.
    
    Provides common functionality for counting services and
    defines the contract for service-level operations.
    """
    
    def __init__(
        self,
        engine: ICountingEngine,
        repository: ICountingRepository,
    ) -> None:
        """Initialize the counting service.
        
        Args:
            engine: Counting engine instance
            repository: Counting repository instance
        """
        self._engine = engine
        self._repository = repository
    
    @abstractmethod
    async def count(self, input_data: CountingInput) -> CountingOutput:
        """Perform counting with full lifecycle management.
        
        This method handles:
        - Input validation
        - Engine state checks
        - Result persistence
        - Statistics update
        - Event publishing
        
        Args:
            input_data: Counting input
            
        Returns:
            Counting output
        """
        pass
    
    @abstractmethod
    async def count_by_category(
        self, 
        input_data: CountingInput,
        category_field: str,
    ) -> Dict[str, int]:
        """Count objects grouped by category.
        
        Args:
            input_data: Counting input
            category_field: Field to group by
            
        Returns:
            Dictionary mapping categories to counts
        """
        pass
    
    @abstractmethod
    async def get_configuration(self) -> CountingConfig:
        """Get current counting configuration.
        
        Returns:
            Current configuration
        """
        pass
    
    @abstractmethod
    async def update_configuration(self, config: Dict[str, Any]) -> None:
        """Update counting configuration.
        
        Args:
            config: Configuration updates
        """
        pass
    
    @abstractmethod
    async def get_statistics(
        self, 
        time_range: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Get counting statistics.
        
        Args:
            time_range: Optional time range filter
            
        Returns:
            Statistics dictionary
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Check if the counting service is healthy.
        
        Returns:
            True if healthy, False otherwise
        """
        pass
