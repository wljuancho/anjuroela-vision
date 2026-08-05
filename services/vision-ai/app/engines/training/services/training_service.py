"""Training engine service base class.

Base service class for training engine operations.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ...shared.interfaces import IEngine
from ..contracts.dto.training_dto import TrainingInput, TrainingOutput, TrainingConfig
from ..contracts.exceptions.training_exceptions import (
    TrainingException,
    TrainingProcessingException,
    TrainingJobNotFoundException,
)
from ..entities.training_entity import TrainingResult, TrainingJobEntity


class TrainingService:
    """Base service class for training engines.
    
    Provides common functionality for training operations while
    delegating specific implementation to derived classes.
    """
    
    def __init__(self, config: Optional[TrainingConfig] = None):
        """Initialize the training service.
        
        Args:
            config: Optional configuration for the service
        """
        self._config = config or TrainingConfig()
        self._jobs: Dict[str, TrainingJobEntity] = {}
    
    @property
    def config(self) -> TrainingConfig:
        """Get the service configuration."""
        return self._config
    
    async def process(self, input_data: TrainingInput) -> TrainingOutput:
        """Process training input and return output.
        
        This method validates input, performs training, and
        returns the result.
        
        Args:
            input_data: The training input
            
        Returns:
            The training output
            
        Raises:
            TrainingException: If processing fails
        """
        await self._validate_input(input_data)
        return await self._perform_training(input_data)
    
    @abstractmethod
    async def _perform_training(
        self, 
        input_data: TrainingInput
    ) -> TrainingOutput:
        """Perform the actual training.
        
        Args:
            input_data: The validated input
            
        Returns:
            The training output
        """
        pass
    
    async def _validate_input(self, input_data: TrainingInput) -> None:
        """Validate the training input.
        
        Args:
            input_data: The input to validate
            
        Raises:
            TrainingException: If validation fails
        """
        if not input_data.dataset_path:
            raise TrainingProcessingException("Dataset path cannot be empty")
        
        if not input_data.model_architecture:
            raise TrainingProcessingException("Model architecture cannot be empty")
        
        if input_data.epochs <= 0:
            raise TrainingProcessingException("Epochs must be positive")
        
        if input_data.learning_rate <= 0:
            raise TrainingProcessingException("Learning rate must be positive")
    
    def _get_or_create_job(
        self, 
        job_id: str,
        model_architecture: str,
        total_epochs: int,
    ) -> TrainingJobEntity:
        """Get or create a training job.
        
        Args:
            job_id: The job identifier
            model_architecture: Model architecture
            total_epochs: Total epochs
            
        Returns:
            The job
        """
        if job_id not in self._jobs:
            self._jobs[job_id] = TrainingJobEntity(
                id=job_id,
                model_architecture=model_architecture,
                total_epochs=total_epochs,
            )
        return self._jobs[job_id]
    
    def _update_job_metrics(
        self,
        job_id: str,
        metrics: Dict[str, float],
        epoch: int,
    ) -> None:
        """Update job metrics.
        
        Args:
            job_id: The job identifier
            metrics: New metrics
            epoch: Current epoch
        """
        if job_id in self._jobs:
            job = self._jobs[job_id]
            job.metrics = metrics
            job.current_epoch = epoch
            job.history.append({
                "epoch": epoch,
                "metrics": metrics,
            })
    
    async def get_job_status(
        self, 
        job_id: str
    ) -> Dict[str, Any]:
        """Get the status of a training job.
        
        Args:
            job_id: The job identifier
            
        Returns:
            Job status information
        """
        job = self._jobs.get(job_id)
        if not job:
            raise TrainingJobNotFoundException(job_id)
        
        return {
            "job_id": job.id,
            "model_architecture": job.model_architecture,
            "status": job.status,
            "current_epoch": job.current_epoch,
            "total_epochs": job.total_epochs,
            "metrics": job.metrics,
        }
    
    async def cancel_training(self, job_id: str) -> None:
        """Cancel a training job.
        
        Args:
            job_id: The job to cancel
        """
        job = self._jobs.get(job_id)
        if job and job.status == "running":
            job.status = "cancelled"
    
    async def get_config(self) -> TrainingConfig:
        """Get the current configuration.
        
        Returns:
            Current configuration
        """
        return self._config
    
    async def update_config(self, config: TrainingConfig) -> None:
        """Update the service configuration.
        
        Args:
            config: New configuration
        """
        self._config = config
