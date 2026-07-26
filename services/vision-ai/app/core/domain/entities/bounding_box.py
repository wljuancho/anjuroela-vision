from __future__ import annotations

from dataclasses import dataclass

from app.core.entities import BaseValueObject


@dataclass(frozen=True)
class BoundingBox(BaseValueObject):
    """Axis-aligned bounding box with normalized coordinates.

    All coordinates are in [0.0, 1.0] range relative to frame dimensions.
    """

    x_min: float
    y_min: float
    x_max: float
    y_max: float

    def __post_init__(self) -> None:
        if not (0.0 <= self.x_min <= 1.0 and 0.0 <= self.x_max <= 1.0):
            raise ValueError("x coordinates must be in [0.0, 1.0]")
        if not (0.0 <= self.y_min <= 1.0 and 0.0 <= self.y_max <= 1.0):
            raise ValueError("y coordinates must be in [0.0, 1.0]")
        if self.x_min > self.x_max:
            raise ValueError("x_min must be <= x_max")
        if self.y_min > self.y_max:
            raise ValueError("y_min must be <= y_max")

    @property
    def width(self) -> float:
        """Bounding box width (normalized)."""
        return self.x_max - self.x_min

    @property
    def height(self) -> float:
        """Bounding box height (normalized)."""
        return self.y_max - self.y_min

    @property
    def area(self) -> float:
        """Bounding box area (normalized)."""
        return self.width * self.height

    @property
    def center(self) -> tuple[float, float]:
        """Center point of the bounding box."""
        cx = (self.x_min + self.x_max) / 2.0
        cy = (self.y_min + self.y_max) / 2.0
        return (cx, cy)

    def intersects(self, other: BoundingBox) -> bool:
        """Check if this bounding box intersects with another."""
        return not (
            self.x_max < other.x_min
            or self.x_min > other.x_max
            or self.y_max < other.y_min
            or self.y_min > other.y_max
        )

    def contains_point(self, x: float, y: float) -> bool:
        """Check if a point is inside this bounding box."""
        return self.x_min <= x <= self.x_max and self.y_min <= y <= self.y_max
