"""Factory for constructing isolated in-process adapter instances.

Every factory call returns a brand-new adapter, so state never leaks between
tests. ``create_all`` returns an ``AdapterSet`` bundling one fresh instance of
each adapter for convenience.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from tests.adapters.broker import InMemoryMessageBroker
from tests.adapters.compute_runtime import InMemoryComputeRuntime
from tests.adapters.observability import InMemoryLoggingAdapter, InMemoryMetrics, InMemoryTelemetry
from tests.adapters.storage import InMemoryStorage


@dataclass
class AdapterSet:
    """A fresh, isolated set of in-process adapters for one test."""

    storage: InMemoryStorage = field(default_factory=InMemoryStorage)
    broker: InMemoryMessageBroker = field(default_factory=InMemoryMessageBroker)
    logger: InMemoryLoggingAdapter = field(default_factory=InMemoryLoggingAdapter)
    telemetry: InMemoryTelemetry = field(default_factory=InMemoryTelemetry)
    metrics: InMemoryMetrics = field(default_factory=InMemoryMetrics)
    compute_runtime: InMemoryComputeRuntime = field(default_factory=InMemoryComputeRuntime)


class AdapterFactory:
    """Constructs a fresh, isolated adapter instance on every call."""

    @staticmethod
    def create_storage() -> InMemoryStorage:
        return InMemoryStorage()

    @staticmethod
    def create_broker() -> InMemoryMessageBroker:
        return InMemoryMessageBroker()

    @staticmethod
    def create_logger() -> InMemoryLoggingAdapter:
        return InMemoryLoggingAdapter()

    @staticmethod
    def create_telemetry() -> InMemoryTelemetry:
        return InMemoryTelemetry()

    @staticmethod
    def create_metrics() -> InMemoryMetrics:
        return InMemoryMetrics()

    @staticmethod
    def create_compute_runtime() -> InMemoryComputeRuntime:
        return InMemoryComputeRuntime()

    @staticmethod
    def create_all() -> AdapterSet:
        return AdapterSet()
