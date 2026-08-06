"""In-process port adapters for deterministic, headless tests.

Each adapter implements a shared port protocol with real method bodies and
isolated per-instance state, so tests can compose the runtime without any
external service (Redis, MinIO, model backends). Use ``AdapterFactory`` to
construct fresh, isolated instances.
"""

from tests.adapters.broker import InMemoryMessageBroker
from tests.adapters.compute_runtime import ComputeRuntimeKeyError, InMemoryComputeRuntime
from tests.adapters.factory import AdapterFactory, AdapterSet
from tests.adapters.observability import (
    InMemoryLoggingAdapter,
    InMemoryMetrics,
    InMemorySpanHandle,
    InMemoryTelemetry,
    LogRecord,
)
from tests.adapters.storage import InMemoryStorage, StorageKeyError

__all__ = [
    "AdapterFactory",
    "AdapterSet",
    "InMemoryStorage",
    "StorageKeyError",
    "InMemoryMessageBroker",
    "InMemoryLoggingAdapter",
    "InMemoryTelemetry",
    "InMemorySpanHandle",
    "InMemoryMetrics",
    "LogRecord",
    "InMemoryComputeRuntime",
    "ComputeRuntimeKeyError",
]
