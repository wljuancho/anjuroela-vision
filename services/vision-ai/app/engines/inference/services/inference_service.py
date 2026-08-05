"""Inference engine service base class.

Base service class for inference engine operations.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from ..contracts.interfaces.inference_engine import IInferenceEngine
from ..contracts.dto import InferenceInput, InferenceOutput, InferenceConfig
from ..repositories.inference_repository import IInferenceRepository


class InferenceServiceBase(ABC):
    """Base class for inference engine services.
    
    Provides common functionality for inference services and
    defines the contract for service-level operations.
    """
    
    def __init__(
        self,
        engine: IInferenceEngine,
        repository: IInferenceRepository,
    ) -> None:
        """Initialize the inference service.
        
        Args:
            engine: Inference engine instance
            repository: Inference repository instance
        """
        self._engine = engine
        self._repository = repository
    
    @abstractmethod
    async def infer(self, input_data: InferenceInput) -> InferenceOutput:
        """Perform inference with full lifecycle management.
        
        This method handles:
        - Input validation
        - Model loading checks
        - Result persistence
        - Statistics update
        - Event publishing
        
        Args:
            input_data: Inference input
            
        Returns:
            Inference output
        """
        pass
    
    @abstractmethod
    async def load_model(
        self, 
        model_name: str, 
        model_path: str,
        config: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Load a model with full lifecycle management.
        
        Args:
            model_name: Name of the model
            model_path: Path to the model file
            config: Optional model configuration
        """
        pass
    
    @abstractmethod
    async def unload_model(self, model_name: str) -> None:
        """Unload a model.
        
        Args:
            model_name: Name of the model to unload
        """
        pass
    
    @abstractmethod
    async def get_loaded_models(self) -> List[str]:
        """Get list of loaded model names.
        
        Returns:
            List of loaded model names
        """
        pass
    
    @abstractmethod
    async def get_configuration(self) -> InferenceConfig:
        """Get current inference configuration.
        
        Returns:
            Current configuration
        """
        pass
    
    @abstractmethod
    async def update_configuration(self, config: Dict[str, Any]) -> None:
        """Update inference configuration.
        
        Args:
            config: Configuration updates
        """
        pass
    
    @abstractmethod
    async def get_statistics(self) -> Dict[str, Any]:
        """Get inference statistics.
        
        Returns:
            Statistics dictionary
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> Dict[str, bool]:
        """Check health of inference components.
        
        Returns:
            Health status of each component
        """
        pass
