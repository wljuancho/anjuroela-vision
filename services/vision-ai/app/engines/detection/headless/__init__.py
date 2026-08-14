"""Headless detection engine.

A dependency-free ``IDetectionEngine`` implementation that performs no
real inference and always reports zero detections. It lets the ``analyze``
pipeline run end-to-end without any ML runtime installed.
"""

from .headless_engine import HeadlessDetectionEngine

__all__ = ["HeadlessDetectionEngine"]
