"""Detection engine service base class.

Base service class for detection engine operations.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..contracts.interfaces.detection_engine import IDetectionEngine
from ..contracts.dto import DetectionInput, DetectionOutput, DetectionConfig
from ..repositories.detection_repository import IDetectionRepository


class DetectionServiceBase(ABC):
    """Base class for detection engine services.
    
    Provides common functionality for detection services and
    defines the contract for service-level operations.
    """
    
    def __init__(
        self,
        engine: IDetectionEngine,
        repository: IDetectionRepository,
    ) -> None:
        """Initialize the detection service.
        
        Args:
            engine: Detection engine instance
            repository: Detection repository instance
        """
        self._engine = engine
        self._repository = repository
    
    @abstractmethod
    async def detect(self, input_data: DetectionInput) -> DetectionOutput:
        """Perform detection with full lifecycle management.
        
        This method handles:
        - Input validation
        - Engine state checks
        - Result persistence
        - Statistics update
        - Event publishing
        
        Args:
            input_data: Detection input
            
        Returns:
            Detection output
        """
        pass
    
    @abstractmethod
    async def detect_batch(
        self, 
        input_data: List[DetectionInput]
    ) -> List[DetectionOutput]:
        """Perform batch detection.
        
        Args:
            input_data: List of detection inputs
            
        Returns:
            List of detection outputs
        """
        pass
    
    @abstractmethod
    async def get_configuration(self) -> DetectionConfig:
        """Get current detection configuration.
        
        Returns:
            Current configuration
        """
        pass
    
    @abstractmethod
    async def update_configuration(self, config: Dict[str, Any]) -> None:
        """Update detection configuration.
        
        Args:
            config: Configuration updates
        """
        pass
    
    @abstractmethod
    async def get_statistics(self) -> Dict[str, Any]:
        """Get detection statistics.
        
        Returns:
            Statistics dictionary
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Check if the detection service is healthy.
        
        Returns:
            True if healthy, False otherwise
        """
        pass
