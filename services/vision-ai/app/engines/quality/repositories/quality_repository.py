"""Quality engine repository interface.

Repository contract for quality operations.
"""

from abc import abstractmethod
from typing import Dict, List, Optional
from uuid import UUID

from ...shared.interfaces import IRepository
from ..entities.quality_entity import QualityAssessment, QualityIssueEntity, QualityThreshold


class IQualityRepository(IRepository[QualityAssessment]):
    """Repository interface for quality assessments and issues."""
    
    @abstractmethod
    async def save_assessment(
        self, 
        assessment: QualityAssessment
    ) -> QualityAssessment:
        """Save a quality assessment.
        
        Args:
            assessment: The assessment to save
            
        Returns:
            The saved assessment
        """
        pass
    
    @abstractmethod
    async def get_assessment_by_id(
        self, 
        assessment_id: UUID
    ) -> Optional[QualityAssessment]:
        """Get a quality assessment by ID.
        
        Args:
            assessment_id: The assessment identifier
            
        Returns:
            The assessment if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def get_recent_assessments(
        self, 
        limit: int = 100
    ) -> List[QualityAssessment]:
        """Get recent quality assessments.
        
        Args:
            limit: Maximum number of results
            
        Returns:
            List of recent assessments
        """
        pass
    
    @abstractmethod
    async def save_issue(
        self, 
        issue: QualityIssueEntity
    ) -> QualityIssueEntity:
        """Save a quality issue.
        
        Args:
            issue: The issue to save
            
        Returns:
            The saved issue
        """
        pass
    
    @abstractmethod
    async def get_issues_by_assessment(
        self, 
        assessment_id: UUID,
        limit: int = 100,
    ) -> List[QualityIssueEntity]:
        """Get all issues for an assessment.
        
        Args:
            assessment_id: The assessment identifier
            limit: Maximum number of results
            
        Returns:
            List of issues
        """
        pass
    
    @abstractmethod
    async def get_issues_by_type(
        self, 
        issue_type: str,
        limit: int = 100,
    ) -> List[QualityIssueEntity]:
        """Get all issues of a specific type.
        
        Args:
            issue_type: The issue type
            limit: Maximum number of results
            
        Returns:
            List of issues
        """
        pass
    
    @abstractmethod
    async def save_threshold(
        self, 
        threshold: QualityThreshold
    ) -> QualityThreshold:
        """Save a quality threshold.
        
        Args:
            threshold: The threshold to save
            
        Returns:
            The saved threshold
        """
        pass
    
    @abstractmethod
    async def get_threshold_by_metric(
        self, 
        metric_name: str
    ) -> Optional[QualityThreshold]:
        """Get threshold for a metric.
        
        Args:
            metric_name: The metric name
            
        Returns:
            The threshold if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def get_all_thresholds(self) -> List[QualityThreshold]:
        """Get all quality thresholds.
        
        Returns:
            List of thresholds
        """
        pass
    
    @abstractmethod
    async def get_quality_statistics(
        self, 
        time_range: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Get quality statistics.
        
        Args:
            time_range: Optional time range filter
            
        Returns:
            Quality statistics
        """
        pass
