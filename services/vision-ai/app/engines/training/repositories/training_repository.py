"""Training engine repository interface.

Repository contract for training operations.
"""

from abc import abstractmethod
from typing import Dict, List, Optional

from ...shared.interfaces import IRepository
from ..entities.training_entity import TrainingResult, TrainingJobEntity, Checkpoint


class ITrainingRepository(IRepository[TrainingResult]):
    """Repository interface for training results and jobs."""
    
    @abstractmethod
    async def save_training_result(
        self, 
        result: TrainingResult
    ) -> TrainingResult:
        """Save a training result.
        
        Args:
            result: The result to save
            
        Returns:
            The saved result
        """
        pass
    
    @abstractmethod
    async def get_result_by_id(
        self, 
        result_id: str
    ) -> Optional[TrainingResult]:
        """Get a training result by ID.
        
        Args:
            result_id: The result identifier
            
        Returns:
            The result if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def get_results_by_job(
        self, 
        job_id: str,
        limit: int = 100,
    ) -> List[TrainingResult]:
        """Get all results for a training job.
        
        Args:
            job_id: The job identifier
            limit: Maximum number of results
            
        Returns:
            List of results
        """
        pass
    
    @abstractmethod
    async def create_job(
        self, 
        job_id: str,
        model_architecture: str,
        total_epochs: int,
    ) -> TrainingJobEntity:
        """Create a new training job.
        
        Args:
            job_id: Unique job identifier
            model_architecture: Model architecture
            total_epochs: Total epochs to train
            
        Returns:
            The created job
        """
        pass
    
    @abstractmethod
    async def get_job(
        self, 
        job_id: str
    ) -> Optional[TrainingJobEntity]:
        """Get a training job by ID.
        
        Args:
            job_id: The job identifier
            
        Returns:
            The job if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def update_job(
        self, 
        job: TrainingJobEntity
    ) -> TrainingJobEntity:
        """Update a training job.
        
        Args:
            job: The job to update
            
        Returns:
            The updated job
        """
        pass
    
    @abstractmethod
    async def delete_job(
        self, 
        job_id: str
    ) -> bool:
        """Delete a training job.
        
        Args:
            job_id: The job identifier
            
        Returns:
            True if deleted, False otherwise
        """
        pass
    
    @abstractmethod
    async def save_checkpoint(
        self, 
        checkpoint: Checkpoint
    ) -> Checkpoint:
        """Save a checkpoint.
        
        Args:
            checkpoint: The checkpoint to save
            
        Returns:
            The saved checkpoint
        """
        pass
    
    @abstractmethod
    async def get_checkpoints_by_job(
        self, 
        job_id: str,
        limit: int = 100,
    ) -> List[Checkpoint]:
        """Get all checkpoints for a job.
        
        Args:
            job_id: The job identifier
            limit: Maximum number of checkpoints
            
        Returns:
            List of checkpoints
        """
        pass
    
    @abstractmethod
    async def get_recent_jobs(
        self, 
        limit: int = 100
    ) -> List[TrainingJobEntity]:
        """Get recent training jobs.
        
        Args:
            limit: Maximum number of results
            
        Returns:
            List of recent jobs
        """
        pass
