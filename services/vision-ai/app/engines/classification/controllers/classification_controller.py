"""Classification engine controller interface.

Controller interface for orchestrating classification operations.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..contracts.dto import ClassificationInput, ClassificationOutput
from ..entities.classification import ClassificationSession


class IClassificationController(ABC):
    """Interface for classification engine controllers.
    
    Controllers orchestrate classification workflows, coordinating
    between engines, repositories, and event publishing.
    """
    
    @abstractmethod
    async def start_session(
        self, 
        config: Optional[Dict[str, Any]] = None,
    ) -> UUID:
        """Start a new classification session.
        
        Args:
            config: Optional configuration overrides
            
        Returns:
            Session identifier
        """
        pass
    
    @abstractmethod
    async def end_session(self, session_id: UUID) -> None:
        """End a classification session.
        
        Args:
            session_id: Session to end
        """
        pass
    
    @abstractmethod
    async def classify_image(
        self, 
        session_id: UUID,
        input_data: ClassificationInput,
    ) -> ClassificationOutput:
        """Classify a single image within a session.
        
        Args:
            session_id: Active session identifier
            input_data: Image to classify
            
        Returns:
            Classification results
        """
        pass
    
    @abstractmethod
    async def classify_batch(
        self, 
        session_id: UUID,
        input_data: List[ClassificationInput],
    ) -> List[ClassificationOutput]:
        """Classify multiple images within a session.
        
        Args:
            session_id: Active session identifier
            input_data: Images to classify
            
        Returns:
            List of classification results
        """
        pass
    
    @abstractmethod
    async def get_session_status(
        self, 
        session_id: UUID
    ) -> Optional[ClassificationSession]:
        """Get status of a classification session.
        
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
        """Check health of all classification components.
        
        Returns:
            Health status of each component
        """
        pass
