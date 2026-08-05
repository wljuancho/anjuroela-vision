"""Detection engine controller interface.

Controller interface for orchestrating detection operations.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..contracts.dto import DetectionInput, DetectionOutput
from ..entities.detection import DetectionSession


class IDetectionController(ABC):
    """Interface for detection engine controllers.
    
    Controllers orchestrate detection workflows, coordinating
    between engines, repositories, and event publishing.
    """
    
    @abstractmethod
    async def start_session(
        self, 
        source_id: str,
        config: Optional[Dict[str, Any]] = None,
    ) -> UUID:
        """Start a new detection session.
        
        Args:
            source_id: Video source identifier
            config: Optional configuration overrides
            
        Returns:
            Session identifier
        """
        pass
    
    @abstractmethod
    async def end_session(self, session_id: UUID) -> None:
        """End a detection session.
        
        Args:
            session_id: Session to end
        """
        pass
    
    @abstractmethod
    async def process_frame(
        self, 
        session_id: UUID,
        input_data: DetectionInput,
    ) -> DetectionOutput:
        """Process a single frame within a session.
        
        Args:
            session_id: Active session identifier
            input_data: Frame to process
            
        Returns:
            Detection results
        """
        pass
    
    @abstractmethod
    async def process_batch(
        self, 
        session_id: UUID,
        input_data: List[DetectionInput],
    ) -> List[DetectionOutput]:
        """Process multiple frames within a session.
        
        Args:
            session_id: Active session identifier
            input_data: Frames to process
            
        Returns:
            List of detection results
        """
        pass
    
    @abstractmethod
    async def get_session_status(
        self, 
        session_id: UUID
    ) -> Optional[DetectionSession]:
        """Get status of a detection session.
        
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
        """Check health of all detection components.
        
        Returns:
            Health status of each component
        """
        pass
