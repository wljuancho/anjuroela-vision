"""Comparison engine DTOs.

Data transfer objects for comparison engine inputs and outputs.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ....shared.dto import EngineInput, EngineOutput


@dataclass(frozen=True)
class ComparisonInput(EngineInput):
    """Input data for comparison operations.
    
    Attributes:
        source_image: First image data or reference
        target_image: Second image data or reference
        source_id: Identifier for the source image
        target_id: Identifier for the target image
        region_of_interest: Optional region to compare
        comparison_metrics: Metrics to compute
    """
    
    source_image: Optional[bytes] = None
    target_image: Optional[bytes] = None
    source_id: Optional[UUID] = None
    target_id: Optional[UUID] = None
    region_of_interest: Optional[Dict[str, float]] = None
    comparison_metrics: List[str] = field(default_factory=lambda: ["ssim", "mse"])


@dataclass(frozen=True)
class ComparisonOutput(EngineOutput):
    """Output data from comparison operations.
    
    Attributes:
        similarity_score: Overall similarity score (0.0 to 1.0)
        diff_image: Image showing differences
        diff_regions: List of regions with significant differences
        metrics: Detailed metric values
        changes_detected: Whether significant changes were detected
    """
    
    similarity_score: float = 0.0
    diff_image: Optional[bytes] = None
    diff_regions: List[Dict[str, Any]] = field(default_factory=list)
    metrics: Dict[str, float] = field(default_factory=dict)
    changes_detected: bool = False


@dataclass(frozen=True)
class DiffRegion:
    """Represents a region with significant differences.
    
    Attributes:
        region_id: Unique identifier for this region
        bounding_box: Bounding box of the region [x, y, width, height]
        change_type: Type of change (addition, removal, modification)
        confidence: Confidence in the change detection
        area: Area of the region in pixels
    """
    
    region_id: UUID = field(default_factory=uuid4)
    bounding_box: List[float] = field(default_factory=list)
    change_type: str = "modification"
    confidence: float = 0.0
    area: float = 0.0


@dataclass(frozen=True)
class ComparisonConfig:
    """Configuration for comparison engine.
    
    Attributes:
        default_metrics: Default metrics to compute
        similarity_threshold: Threshold for change detection
        min_diff_region_size: Minimum size for diff regions (pixels)
        max_diff_regions: Maximum number of diff regions to return
        use_gpu: Whether to use GPU acceleration
    """
    
    default_metrics: List[str] = field(default_factory=lambda: ["ssim", "mse"])
    similarity_threshold: float = 0.8
    min_diff_region_size: int = 100
    max_diff_regions: int = 100
    use_gpu: bool = True
