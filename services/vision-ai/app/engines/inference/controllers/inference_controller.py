"""Inference engine controller interface.

Controller interface for orchestrating inference operations.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..contracts.dto import InferenceInput, InferenceOutput
from ..entities.inference import InferenceSession


class IInferenceController(ABC):
    """Interface for inference engine controllers.
    
    Controllers orchestrate inference workflows, coordinating
    between engines, repositories, and event publishing.
    """
    
    @abstractmethod
    async def start_session(
        self, 
        config: Optional[Dict[str, Any]] = None,
    ) -> UUID:
        """Start a new inference session.
        
        Args:
            config: Optional configuration overrides
            
        Returns:
            Session identifier
        """
        pass
    
    @abstractmethod
    async def end_session(self, session_id: UUID) -> None:
        """End an inference session.
        
        Args:
            session_id: Session to end
        """
        pass
    
    @abstractmethod
    async def run_inference(
        self, 
        session_id: UUID,
        input_data: InferenceInput,
    ) -> InferenceOutput:
        """Run inference within a session.
        
        Args:
            session_id: Active session identifier
            input_data: Input data for inference
            
        Returns:
            Inference results
        """
        pass
    
    @abstractmethod
    async def load_model(
        self, 
        session_id: UUID,
        model_name: str,
        model_path: str,
        config: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Load a model within a session.
        
        Args:
            session_id: Active session identifier
            model_name: Name of the model
            model_path: Path to the model file
            config: Optional model configuration
        """
        pass
    
    @abstractmethod
    async def unload_model(
        self, 
        session_id: UUID,
        model_name: str,
    ) -> None:
        """Unload a model within a session.
        
        Args:
            session_id: Active session identifier
            model_name: Name of the model to unload
        """
        pass
    
    @abstractmethod
    async def get_session_status(
        self, 
        session_id: UUID
    ) -> Optional[InferenceSession]:
        """Get status of an inference session.
        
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
        """Check health of all inference components.
        
        Returns:
            Health status of each component
        """
        pass
