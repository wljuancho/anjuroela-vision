"""Infrastructure adapters behind technology-neutral engine contracts."""

from .catalog import CatalogVisualEntry, InMemoryVisualCatalog
from .inference import (
    AndroidInferenceAdapter,
    InferenceModelDescriptor,
    ServerInferenceAdapter,
)

__all__ = [
    "CatalogVisualEntry",
    "InMemoryVisualCatalog",
    "InferenceModelDescriptor",
    "ServerInferenceAdapter",
    "AndroidInferenceAdapter",
]