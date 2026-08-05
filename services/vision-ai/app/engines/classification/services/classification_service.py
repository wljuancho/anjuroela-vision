"""Classification engine service base class.

Base service class for classification engine operations.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..contracts.interfaces.classification_engine import IClassificationEngine
from ..contracts.dto import ClassificationInput, ClassificationOutput, ClassificationConfig
from ..repositories.classification_repository import IClassificationRepository


class ClassificationServiceBase(ABC):
    """Base class for classification engine services.
    
    Provides common functionality for classification services and
    defines the contract for service-level operations.
    """
    
    def __init__(
        self,
        engine: IClassificationEngine,
        repository: IClassificationRepository,
    ) -> None:
        """Initialize the classification service.
        
        Args:
            engine: Classification engine instance
            repository: Classification repository instance
        """
        self._engine = engine
        self._repository = repository
    
    @abstractmethod
    async def classify(self, input_data: ClassificationInput) -> ClassificationOutput:
        """Perform classification with full lifecycle management.
        
        This method handles:
        - Input validation
        - Engine state checks
        - Result persistence
        - Statistics update
        - Event publishing
        
        Args:
            input_data: Classification input
            
        Returns:
            Classification output
        """
        pass
    
    @abstractmethod
    async def classify_batch(
        self, 
        input_data: List[ClassificationInput]
    ) -> List[ClassificationOutput]:
        """Perform batch classification.
        
        Args:
            input_data: List of classification inputs
            
        Returns:
            List of classification outputs
        """
        pass
    
    @abstractmethod
    async def get_configuration(self) -> ClassificationConfig:
        """Get current classification configuration.
        
        Returns:
            Current configuration
        """
        pass
    
    @abstractmethod
    async def update_configuration(self, config: Dict[str, Any]) -> None:
        """Update classification configuration.
        
        Args:
            config: Configuration updates
        """
        pass
    
    @abstractmethod
    async def get_statistics(self) -> Dict[str, Any]:
        """Get classification statistics.
        
        Returns:
            Statistics dictionary
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Check if the classification service is healthy.
        
        Returns:
            True if healthy, False otherwise
        """
        pass
