"""Training engine interface.

Defines the contract for training engines that can
train models from scratch or fine-tune existing models.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional

from ...shared.interfaces import IEngine
from ..contracts.dto import TrainingInput, TrainingOutput


class ITrainingEngine(IEngine[TrainingInput, TrainingOutput]):
    """Interface for training engines.
    
    Training engines train models from scratch or fine-tune
    existing models using training datasets.
    """
    
    @abstractmethod
    async def train(self, input_data: TrainingInput) -> TrainingOutput:
        """Train a model with the provided data.
        
        Args:
            input_data: Training input containing dataset and config
            
        Returns:
            Training output with results
            
        Raises:
            TrainingException: If training fails
        """
        pass
    
    @abstractmethod
    async def get_training_status(
        self, 
        job_id: str
    ) -> Dict[str, Any]:
        """Get the status of a training job.
        
        Args:
            job_id: The training job identifier
            
        Returns:
            Training status information
        """
        pass
    
    @abstractmethod
    async def cancel_training(self, job_id: str) -> None:
        """Cancel a training job.
        
        Args:
            job_id: The training job to cancel
        """
        pass
    
    @abstractmethod
    async def save_checkpoint(
        self, 
        job_id: str,
        epoch: int
    ) -> str:
        """Save a training checkpoint.
        
        Args:
            job_id: The training job identifier
            epoch: The epoch to save
            
        Returns:
            Checkpoint path
        """
        pass
    
    @abstractmethod
    async def load_checkpoint(
        self, 
        checkpoint_path: str
    ) -> Dict[str, Any]:
        """Load a training checkpoint.
        
        Args:
            checkpoint_path: Path to the checkpoint
            
        Returns:
            Checkpoint information
        """
        pass
    
    @abstractmethod
    async def get_training_history(
        self, 
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get the training history.
        
        Args:
            limit: Maximum number of entries
            
        Returns:
            List of training history entries
        """
        pass
    
    @abstractmethod
    async def get_supported_models(self) -> List[str]:
        """Get list of supported model architectures.
        
        Returns:
            List of model names
        """
        pass
