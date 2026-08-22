"""Frame sampling policy independent from detection or tracking runtimes."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FrameSamplingPolicy:
    """Select detection frames while allowing tracking between them."""

    interval: int = 1

    def __post_init__(self) -> None:
        if self.interval < 1:
            raise ValueError("Sampling interval must be at least 1")

    def should_detect(self, frame_number: int) -> bool:
        """Return whether a frame should trigger heavy detection."""
        if frame_number < 0:
            raise ValueError("Frame number cannot be negative")
        return frame_number % self.interval == 0