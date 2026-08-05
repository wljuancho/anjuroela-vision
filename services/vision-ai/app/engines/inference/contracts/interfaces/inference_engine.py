"""Inference engine interface.

Defines the contract for inference engines that can
run model inference on input data.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional

from ...shared.interfaces import IEngine
from ..contracts.dto import InferenceInput, InferenceOutput


class IInferenceEngine(IEngine[InferenceInput, InferenceOutput]):
    """Interface for inference engines.
    
    Inference engines load and run AI models to perform
    predictions on input data.
    """
    
    @abstractmethod
    async def infer(self, input_data: InferenceInput) -> InferenceOutput:
        """Run inference on the provided input.
        
        Args:
            input_data: Inference input containing model and data
            
        Returns:
            Inference output with predictions
            
        Raises:
            InferenceException: If inference fails
        """
        pass
    
    @abstractmethod
    async def load_model(
        self, 
        model_name: str, 
        model_path: str,
        config: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Load a model for inference.
        
        Args:
            model_name: Name of the model
            model_path: Path to the model file
            config: Optional model configuration
            
        Raises:
            InferenceException: If model loading fails
        """
        pass
    
    @abstractmethod
    async def unload_model(self, model_name: str) -> None:
        """Unload a model.
        
        Args:
            model_name: Name of the model to unload
            
        Raises:
            InferenceException: If model unloading fails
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
    async def get_model_info(
        self, 
        model_name: str
    ) -> Optional[Dict[str, Any]]:
        """Get information about a loaded model.
        
        Args:
            model_name: Name of the model
            
        Returns:
            Model information dictionary
        """
        pass
    
    @abstractmethod
    async def warmup(
        self, 
        model_name: str,
        input_shape: Optional[List[int]] = None,
    ) -> None:
        """Warmup a model with dummy input.
        
        Args:
            model_name: Name of the model
            input_shape: Optional input shape for warmup
            
        Raises:
            InferenceException: If warmup fails
        """
        pass
    
    @abstractmethod
    async def get_performance_metrics(
        self, 
        model_name: str
    ) -> Dict[str, float]:
        """Get performance metrics for a model.
        
        Args:
            model_name: Name of the model
            
        Returns:
            Dictionary of performance metrics
        """
        pass
