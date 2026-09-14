"""ONNX Runtime compute adapter.

Implements the existing ``shared.ports.ComputeRuntimePort`` so consumers
stay decoupled from the concrete inference backend. The adapter owns the
``onnxruntime.InferenceSession`` lifecycle (one session per loaded model,
reused across inference calls) and is responsible for provider validation,
shape checks, and typed error reporting. It never applies model-specific
postprocessing: ``infer`` returns the raw output of the graph.
"""

from __future__ import annotations

import importlib.util
import os
from typing import Any, Dict, List, Optional, Sequence

from shared.ports import ComputeRuntimePort

DEFAULT_INPUT_SHAPES = [(1, 3, 416, 416)]
DEFAULT_OUTPUT_SHAPES = [(1, 3549, 85)]

_ort = None
_ort_checked = False
_np = None


def _get_ort() -> Any:
    """Lazily import ``onnxruntime`` once; ``None`` when not installed.

    Kept lazy so importing the adapter (or the app) does not load the
    concrete backend into the process until it is actually used.
    """
    global _ort, _ort_checked
    if _ort is None and not _ort_checked:
        _ort_checked = True
        if importlib.util.find_spec("onnxruntime") is not None:
            import onnxruntime  # type: ignore
            _ort = onnxruntime
    return _ort


def _get_np() -> Any:
    """Lazily import ``numpy`` once; used only at real inference time."""
    global _np
    if _np is None:
        import numpy as np
        _np = np
    return _np


class ComputeRuntimeAdapterError(Exception):
    """Base error for failures raised by the ONNX runtime adapter."""


class RuntimeUnavailableError(ComputeRuntimeAdapterError):
    """Raised when the ``onnxruntime`` package is not installed."""

    def __init__(self) -> None:
        super().__init__(
            "onnxruntime is not installed; install 'onnxruntime>=1.19' to use the real compute runtime"
        )


class ModelNotFoundError(ComputeRuntimeAdapterError):
    """Raised when the requested model file does not exist."""

    def __init__(self, model_path: str) -> None:
        self.model_path = model_path
        super().__init__(f"Model file not found: {model_path}")


class InvalidModelFileError(ComputeRuntimeAdapterError):
    """Raised when the requested model file is not an ``.onnx`` file."""

    def __init__(self, model_path: str) -> None:
        self.model_path = model_path
        super().__init__(
            f"Model file is not an .onnx file: {model_path}"
        )


class ProviderUnavailableError(ComputeRuntimeAdapterError):
    """Raised when a requested execution provider is not available."""

    def __init__(self, missing: Sequence[str], available: Sequence[str]) -> None:
        self.missing = list(missing)
        self.available = sorted(available)
        super().__init__(
            f"Requested execution provider(s) not available: {self.missing}. "
            f"Available providers: {self.available}"
        )


class ShapeMismatchError(ComputeRuntimeAdapterError):
    """Raised when the loaded model declares mismatched input/output shapes."""

    def __init__(self, tensor_name: str, expected: Sequence[Any], actual: Sequence[Any]) -> None:
        self.tensor_name = tensor_name
        self.expected = tuple(expected)
        self.actual = tuple(actual)
        super().__init__(
            f"Shape mismatch for tensor '{tensor_name}': expected {self.expected}, "
            f"model declares {self.actual}"
        )


class ModelAlreadyLoadedError(ComputeRuntimeAdapterError):
    """Raised when a model is loaded twice under the same handle."""

    def __init__(self, model_handle: str) -> None:
        self.model_handle = model_handle
        super().__init__(f"Model is already loaded under handle '{model_handle}'")


class UnknownModelHandleError(ComputeRuntimeAdapterError):
    """Raised when inference or release references an unknown model handle."""

    def __init__(self, model_handle: str) -> None:
        self.model_handle = model_handle
        super().__init__(f"Unknown model handle '{model_handle}'")


class InferenceError(ComputeRuntimeAdapterError):
    """Raised when a runtime inference call fails."""

    def __init__(self, model_handle: str, cause: BaseException) -> None:
        self.model_handle = model_handle
        self.cause = cause
        super().__init__(f"Inference failed for '{model_handle}': {cause}")


def _provider_device_type(provider: str) -> str:
    """Classify a provider name as GPU or CPU without pretending hardware exists."""
    lower = provider.lower()
    gpu_markers = ("cuda", "rocm", "tensorrt", "migraphx", "dml")
    return "gpu" if any(marker in lower for marker in gpu_markers) else "cpu"


class OnnxRuntimeComputeRuntimeAdapter:
    """A real compute runtime adapter backed by ONNX Runtime.

    Satisfies the ``ComputeRuntimePort`` protocol: consumers can only reach
    the backend through ``load_model`` / ``infer`` / ``release_model`` plus
    the capability properties. Each loaded model keeps a single
    ``InferenceSession`` that is reused for every inference call.
    """

    def __init__(
        self,
        providers: Optional[Sequence[str]] = None,
        expected_input_shapes: Optional[Sequence[Sequence[Any]]] = None,
        expected_output_shapes: Optional[Sequence[Sequence[Any]]] = None,
        session_options: Any = None,
    ) -> None:
        self._providers: List[str] = list(providers or ["CPUExecutionProvider"])
        self._expected_input_shapes = self._normalize_shapes(
            expected_input_shapes or DEFAULT_INPUT_SHAPES
        )
        self._expected_output_shapes = self._normalize_shapes(
            expected_output_shapes or DEFAULT_OUTPUT_SHAPES
        )
        self._session_options = session_options
        self._sessions: Dict[str, Any] = {}
        self._used_providers: List[str] = []

    @staticmethod
    def _normalize_shapes(shapes: Sequence[Sequence[Any]]) -> tuple[tuple[Any, ...], ...]:
        return tuple(tuple(shape) for shape in shapes)

    @property
    def device_type(self) -> str:
        """Device type derived only from providers actually in use (never guessed)."""
        used = self._used_providers
        if not used:
            return "cpu"
        return "gpu" if any(_provider_device_type(p) == "gpu" for p in used) else "cpu"

    @property
    def available_device(self) -> str:
        """Identifier of the device currently in use (indexed from 0)."""
        return f"{self.device_type}:0"

    @property
    def supported_precision(self) -> list[str]:
        """Precisions the backend actually supports on the device in use."""
        precisions = ["fp32"]
        if self.device_type == "gpu":
            precisions.append("fp16")
        return precisions

    def load_model_sync(
        self,
        model_id: str,
        model_path: str,
        options: Optional[dict[str, Any]] = None,
    ) -> str:
        """Synchronous load used at wiring time; ``async load_model`` delegates here."""
        ort = _get_ort()
        if ort is None:
            raise RuntimeUnavailableError()

        if not os.path.exists(model_path):
            raise ModelNotFoundError(model_path)

        if not os.path.splitext(model_path)[1].lower() == ".onnx":
            raise InvalidModelFileError(model_path)

        if model_id in self._sessions:
            raise ModelAlreadyLoadedError(model_id)

        options = options or {}
        requested = list(options.get("execution_providers") or self._providers)
        available = set(ort.get_available_providers())
        missing = [provider for provider in requested if provider not in available]
        if missing:
            raise ProviderUnavailableError(missing, sorted(available))

        session = ort.InferenceSession(
            str(model_path),
            providers=requested,
            sess_options=self._session_options,
        )
        self._validate_shapes(
            session,
            tuple(options.get("expected_input_shapes") or self._expected_input_shapes),
            tuple(options.get("expected_output_shapes") or self._expected_output_shapes),
        )

        self._sessions[model_id] = session
        self._used_providers = sorted(set(self._used_providers) | set(session.get_providers()))
        return model_id

    @staticmethod
    def _validate_shapes(
        session: Any,
        expected_inputs: Sequence[Sequence[Any]],
        expected_outputs: Sequence[Sequence[Any]],
    ) -> None:
        """Validate declared graph shapes, skipping symbolic (str/None) dimensions."""
        inputs = session.get_inputs()
        outputs = session.get_outputs()

        for tensor, expected in zip(inputs, expected_inputs):
            _validate_tensor_shape(tensor, expected)
        for tensor, expected in zip(outputs, expected_outputs):
            _validate_tensor_shape(tensor, expected)

    async def load_model(
        self,
        model_id: str,
        model_path: str,
        options: Optional[dict[str, Any]] = None,
    ) -> str:
        """Load a model and return a handle usable for inference."""
        return self.load_model_sync(model_id, model_path, options)

    async def infer(
        self,
        model_handle: str,
        input_data: Any,
        params: Optional[dict[str, Any]] = None,
    ) -> Any:
        """Run inference reusing the cached session and return the raw output."""
        session = self._sessions.get(model_handle)
        if session is None:
            raise UnknownModelHandleError(model_handle)
        np = _get_np()
        if not isinstance(input_data, np.ndarray):
            raise InferenceError(
                model_handle,
                ValueError("input_data must be a numpy.ndarray"),
            )
        try:
            input_name = session.get_inputs()[0].name
            return session.run(None, {input_name: input_data})
        except Exception as exc:  # noqa: BLE001 - wrap any runtime failure
            raise InferenceError(model_handle, exc)

    async def release_model(self, model_handle: str) -> None:
        """Release a loaded model and its associated resources."""
        session = self._sessions.pop(model_handle, None)
        if session is None:
            raise UnknownModelHandleError(model_handle)


def _validate_tensor_shape(tensor: Any, expected: Sequence[Any]) -> None:
    """Reject a tensor whose concrete dimensions disagree with the expected shape."""
    actual = tensor.shape
    if len(actual) != len(expected):
        raise ShapeMismatchError(tensor.name, expected, actual)
    for actual_dim, expected_dim in zip(actual, expected):
        if isinstance(expected_dim, int) and expected_dim > 0 and actual_dim != expected_dim:
            raise ShapeMismatchError(tensor.name, expected, actual)