"""Detection engine repository interface.

Repository interface for persisting detection configuration and state.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..entities.detection import Detection, DetectionSession, DetectionStatistics


class IDetectionRepository(ABC):
    """Interface for detection data persistence.
    
    Defines the contract for storing and retrieving detection
    configuration, results, and statistics.
    """
    
    @abstractmethod
    async def save_configuration(
        self, 
        engine_id: str, 
        config: Dict[str, Any]
    ) -> None:
        """Save detection engine configuration.
        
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
        """Get detection engine configuration.
        
        Args:
            engine_id: Identifier of the engine instance
            
        Returns:
            Configuration dictionary or None if not found
        """
        pass
    
    @abstractmethod
    async def save_detection(self, detection: Detection) -> None:
        """Save a detection result.
        
        Args:
            detection: Detection to save
        """
        pass
    
    @abstractmethod
    async def save_detections(self, detections: List[Detection]) -> None:
        """Save multiple detection results.
        
        Args:
            detections: List of detections to save
        """
        pass
    
    @abstractmethod
    async def get_detections_by_frame(
        self, 
        frame_number: int,
        source_id: Optional[str] = None,
    ) -> List[Detection]:
        """Get all detections for a specific frame.
        
        Args:
            frame_number: Frame number to get detections for
            source_id: Optional source identifier filter
            
        Returns:
            List of detections for the frame
        """
        pass
    
    @abstractmethod
    async def get_detections_by_session(
        self, 
        session_id: UUID
    ) -> List[Detection]:
        """Get all detections for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            List of detections in the session
        """
        pass
    
    @abstractmethod
    async def save_session(self, session: DetectionSession) -> None:
        """Save a detection session.
        
        Args:
            session: Session to save
        """
        pass
    
    @abstractmethod
    async def get_session(self, session_id: UUID) -> Optional[DetectionSession]:
        """Get a detection session by ID.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session or None if not found
        """
        pass
    
    @abstractmethod
    async def get_statistics(
        self, 
        engine_id: str,
        time_range: Optional[Dict[str, Any]] = None,
    ) -> DetectionStatistics:
        """Get detection statistics.
        
        Args:
            engine_id: Engine identifier
            time_range: Optional time range filter
            
        Returns:
            Detection statistics
        """
        pass
    
    @abstractmethod
    async def clear_old_detections(
        self, 
        older_than_days: int
    ) -> int:
        """Clear detections older than specified days.
        
        Args:
            older_than_days: Delete detections older than this
            
        Returns:
            Number of detections deleted
        """
        pass
