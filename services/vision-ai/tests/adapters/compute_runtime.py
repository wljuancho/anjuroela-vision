"""In-process ComputeRuntimePort adapter for deterministic model execution."""

from __future__ import annotations

from typing import Any


class ComputeRuntimeKeyError(KeyError):
    """Raised when a model handle is unknown to the runtime."""


class InMemoryComputeRuntime:
    """A real in-process implementation of the ComputeRuntimePort protocol.

    Models are registered under handles; ``infer`` echoes the input with a
    status marker so consumers can assert on the request round-trip. State is
    per instance.
    """

    @property
    def device_type(self) -> str:
        """Device type of the runtime."""
        return "cpu"

    @property
    def available_device(self) -> str:
        """Identifier of the device currently in use."""
        return "cpu:0"

    @property
    def supported_precision(self) -> list[str]:
        """Precisions supported by the runtime."""
        return ["fp32", "fp16"]

    def __init__(self) -> None:
        self._models: dict[str, dict[str, Any]] = {}
        self._sequence: int = 0

    @property
    def loaded_models(self) -> dict[str, dict[str, Any]]:
        """All loaded ``handle -> model`` registrations."""
        return {handle: dict(entry) for handle, entry in self._models.items()}

    def is_loaded(self, model_handle: str) -> bool:
        """Return whether a model handle is loaded."""
        return model_handle in self._models

    async def load_model(
        self,
        model_id: str,
        model_path: str,
        options: dict[str, Any] | None = None,
    ) -> str:
        """Load a model and return a unique handle usable for inference."""
        self._sequence += 1
        handle = f"{model_id}@{self._sequence}"
        self._models[handle] = {
            "model_id": model_id,
            "model_path": model_path,
            "options": dict(options or {}),
        }
        return handle

    async def infer(
        self,
        model_handle: str,
        input_data: Any,
        params: dict[str, Any] | None = None,
    ) -> Any:
        """Run inference for the given input and return the raw result."""
        if model_handle not in self._models:
            raise ComputeRuntimeKeyError(f"Unknown model handle '{model_handle}'")
        return {
            "model_handle": model_handle,
            "input": input_data,
            "params": dict(params or {}),
            "status": "ok",
        }

    async def release_model(self, model_handle: str) -> None:
        """Release a loaded model and its associated resources."""
        if model_handle not in self._models:
            raise ComputeRuntimeKeyError(f"Unknown model handle '{model_handle}'")
        del self._models[model_handle]
