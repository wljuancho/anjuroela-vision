"""Counting engine interface.

Defines the contract for counting engines that can
count objects and provide statistics.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional

from ...shared.interfaces import IEngine
from ..contracts.dto import CountingInput, CountingOutput


class ICountingEngine(IEngine[CountingInput, CountingOutput]):
    """Interface for counting engines.
    
    Counting engines analyze inputs to count objects and provide
    statistical information about the counts.
    """
    
    @abstractmethod
    async def count(self, input_data: CountingInput) -> CountingOutput:
        """Count objects in the provided input.
        
        Args:
            input_data: Counting input containing objects to count
            
        Returns:
            Counting output with count results and statistics
            
        Raises:
            CountingException: If counting fails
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
    async def get_statistics(
        self, 
        time_range: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Get counting statistics over time.
        
        Args:
            time_range: Optional time range filter
            
        Returns:
            Statistics dictionary
        """
        pass
    
    @abstractmethod
    async def set_threshold(
        self, 
        threshold_type: str, 
        value: float
    ) -> None:
        """Set a counting threshold.
        
        Args:
            threshold_type: Type of threshold
            value: Threshold value
            
        Raises:
            CountingException: If threshold is invalid
        """
        pass
    
    @abstractmethod
    async def get_thresholds(self) -> Dict[str, float]:
        """Get all configured thresholds.
        
        Returns:
            Dictionary of threshold types to values
        """
        pass
    
    @abstractmethod
    async def reset_counts(self) -> None:
        """Reset all counters.
        
        Clears all accumulated count data.
        """
        pass
