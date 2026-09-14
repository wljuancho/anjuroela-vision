"""Infrastructure adapters behind technology-neutral engine contracts."""

from .catalog import CatalogVisualEntry, InMemoryVisualCatalog
from .compute.onnx_runtime_adapter import (
    ComputeRuntimeAdapterError,
    InferenceError,
    InvalidModelFileError,
    ModelAlreadyLoadedError,
    ModelNotFoundError,
    OnnxRuntimeComputeRuntimeAdapter,
    ProviderUnavailableError,
    RuntimeUnavailableError,
    ShapeMismatchError,
    UnknownModelHandleError,
)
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
    "OnnxRuntimeComputeRuntimeAdapter",
    "ComputeRuntimeAdapterError",
    "RuntimeUnavailableError",
    "ModelNotFoundError",
    "InvalidModelFileError",
    "ProviderUnavailableError",
    "ShapeMismatchError",
    "ModelAlreadyLoadedError",
    "UnknownModelHandleError",
    "InferenceError",
]