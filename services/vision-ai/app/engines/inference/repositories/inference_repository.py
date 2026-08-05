"""Inference engine repository interface.

Repository interface for persisting inference configuration and results.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..entities.inference import InferenceResult, InferenceSession, LoadedModel


class IInferenceRepository(ABC):
    """Interface for inference data persistence.
    
    Defines the contract for storing and retrieving inference
    configuration, results, and model information.
    """
    
    @abstractmethod
    async def save_configuration(
        self, 
        engine_id: str, 
        config: Dict[str, Any]
    ) -> None:
        """Save inference engine configuration.
        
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
        """Get inference engine configuration.
        
        Args:
            engine_id: Identifier of the engine instance
            
        Returns:
            Configuration dictionary or None if not found
        """
        pass
    
    @abstractmethod
    async def save_result(self, result: InferenceResult) -> None:
        """Save an inference result.
        
        Args:
            result: Result to save
        """
        pass
    
    @abstractmethod
    async def save_results(self, results: List[InferenceResult]) -> None:
        """Save multiple inference results.
        
        Args:
            results: List of results to save
        """
        pass
    
    @abstractmethod
    async def get_result(self, result_id: UUID) -> Optional[InferenceResult]:
        """Get an inference result by ID.
        
        Args:
            result_id: Result identifier
            
        Returns:
            Result or None if not found
        """
        pass
    
    @abstractmethod
    async def get_results_by_model(
        self, 
        model_name: str,
        time_range: Optional[Dict[str, Any]] = None,
    ) -> List[InferenceResult]:
        """Get results for a specific model.
        
        Args:
            model_name: Model name
            time_range: Optional time range filter
            
        Returns:
            List of results for the model
        """
        pass
    
    @abstractmethod
    async def save_loaded_model(self, model: LoadedModel) -> None:
        """Save information about a loaded model.
        
        Args:
            model: Loaded model information
        """
        pass
    
    @abstractmethod
    async def get_loaded_model(
        self, 
        model_name: str
    ) -> Optional[LoadedModel]:
        """Get information about a loaded model.
        
        Args:
            model_name: Name of the model
            
        Returns:
            Loaded model information or None if not found
        """
        pass
    
    @abstractmethod
    async def get_all_loaded_models(self) -> List[LoadedModel]:
        """Get all loaded models.
        
        Returns:
            List of loaded models
        """
        pass
    
    @abstractmethod
    async def remove_loaded_model(self, model_name: str) -> None:
        """Remove information about a loaded model.
        
        Args:
            model_name: Name of the model to remove
        """
        pass
    
    @abstractmethod
    async def save_session(self, session: InferenceSession) -> None:
        """Save an inference session.
        
        Args:
            session: Session to save
        """
        pass
    
    @abstractmethod
    async def get_session(
        self, 
        session_id: UUID
    ) -> Optional[InferenceSession]:
        """Get an inference session by ID.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session or None if not found
        """
        pass
    
    @abstractmethod
    async def clear_old_results(
        self, 
        older_than_days: int
    ) -> int:
        """Clear old inference results.
        
        Args:
            older_than_days: Delete results older than this
            
        Returns:
            Number of results deleted
        """
        pass
