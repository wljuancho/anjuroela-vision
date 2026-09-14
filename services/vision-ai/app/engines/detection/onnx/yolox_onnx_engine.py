"""Real YOLOX-Nano detection engine behind the ``IDetectionEngine`` contract.

Runs genuine ONNX inference through an ``OnnxRuntimeComputeRuntimeAdapter``
(default) or any injected ``ComputeRuntimePort``. The engine owns model
pre/post-processing; the runtime adapter owns the session lifecycle.

.. note:: YOLOX decoder contract (PENDING — do not improvise)
   The YOLOX-Nano graph emits a raw tensor of shape ``(1, 3549, 85)``:
   3549 candidate boxes across the three FPN strides (13^2 + 26^2 + 52^2)
   and 85 values per candidate (4 bbox + 1 objectness + 80 COCO class
   scores). No decode/grid-decode/NMS implementation exists in this repo, so
   this change keeps ``detect`` faithful but honest: it executes real
   inference and returns an empty detection list flagged
   ``metadata["decode"] == "pending"``. Implementing decode is a follow-up
   change (see ``openspec/changes/vision-ai-real-compute-runtime/specs/
   yolox-detection-engine/spec.md`` — "Contract mapping with documented
   pending decoder"). Detection precision is NOT claimed as validated.
"""

from __future__ import annotations

from time import perf_counter
from typing import Any, Dict, List, Optional, Sequence, Tuple

from shared.ports import ComputeRuntimePort

from app.adapters import (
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
from app.engines.detection import IDetectionEngine
from app.engines.detection.contracts.dto import DetectionInput, DetectionOutput
from app.engines.detection.contracts.exceptions import (
    DetectionException,
    DetectionInputException,
    DetectionModelNotFoundException,
    DetectionProcessingException,
)

LETTERBOX_FILL: int = 114

_np = None


def _get_np() -> Any:
    """Lazily import ``numpy`` once, keeping engine imports backend-free."""
    global _np
    if _np is None:
        import numpy as np
        _np = np
    return _np


class YOLOXOnnxDetectionEngine(IDetectionEngine):
    """Real detection engine running YOLOX-Nano through a compute runtime port.

    The engine is wired eagerly at startup when ``VISION_COMPUTE_RUNTIME`` is
    ``onnx``. When the model cannot be loaded (missing file, invalid provider,
    or ``onnxruntime`` not installed), the ``ready`` property is ``False`` so
    the composition root can fall back to ``HeadlessDetectionEngine`` without
    breaking the analyze pipeline.
    """

    ENGINE_ID = "yolox-onnx-detector-1"
    DEFAULT_THRESHOLD = 0.5
    DEFAULT_NMS_THRESHOLD = 0.4

    def __init__(
        self,
        model_id: Optional[str] = None,
        model_path: Optional[str] = None,
        input_size: Optional[Tuple[int, int]] = None,
        execution_providers: Optional[Sequence[str]] = None,
        confidence_threshold: float = DEFAULT_THRESHOLD,
        nms_threshold: float = DEFAULT_NMS_THRESHOLD,
        compute_runtime: Optional[ComputeRuntimePort] = None,
        classes: Optional[Sequence[str]] = None,
    ) -> None:
        self._model_id = model_id or "yolox-nano"
        self._model_path = model_path or ""
        self._input_size = tuple(input_size or (416, 416))
        self._execution_providers = list(
            execution_providers or ["CPUExecutionProvider"]
        )
        self._nms_threshold = nms_threshold
        self._classes = list(classes) if classes else None
        self._compute = compute_runtime
        self._uses_real_runtime = compute_runtime is None
        self._handle: Optional[str] = None
        self._load_error: Optional[BaseException] = None
        self._initialized = False
        self._running = False
        self._threshold = confidence_threshold
        self._try_construct_load()

    def _try_construct_load(self) -> None:
        """Attempt a synchronous model load at construction for startup wiring."""
        if self._compute is None:
            self._compute = OnnxRuntimeComputeRuntimeAdapter(
                providers=self._execution_providers
            )
        if not self._model_path and self._uses_real_runtime:
            self._load_error = ValueError("model_path is not configured")
            return
        if self._model_path and hasattr(self._compute, "load_model_sync"):
            try:
                self._handle = self._compute.load_model_sync(  # type: ignore[attr-defined]
                    self._model_id,
                    self._model_path,
                    self._load_options(),
                )
            except Exception as exc:  # noqa: BLE001 - records any load failure
                self._load_error = exc

    def _load_options(self) -> Dict[str, Any]:
        target_w, target_h = self._input_size
        return {
            "execution_providers": list(self._execution_providers),
            "expected_input_shapes": [(1, 3, target_h, target_w)],
        }

    @property
    def ready(self) -> bool:
        """True when the real model is loaded and inference is possible."""
        return self._handle is not None

    @property
    def load_error(self) -> Optional[BaseException]:
        """The load failure recorded at construction/initialize, if any."""
        return self._load_error

    @property
    def model_version(self) -> str:
        """Version string reported in detection output."""
        return self._model_id

    async def initialize(self, config: Dict[str, Any]) -> None:
        if self._handle is None and self._compute is not None:
            model_path = str(config.get("model_path") or self._model_path)
            model_id = str(config.get("model_id") or self._model_id)
            if model_path:
                try:
                    self._handle = await self._compute.load_model(
                        model_id,
                        model_path,
                        self._load_options(),
                    )
                    self._model_path = model_path
                    self._model_id = model_id
                except Exception as exc:  # noqa: BLE001 - maps adapter failures
                    self._load_error = exc
        self._initialized = True

    async def start(self) -> None:
        if not self._initialized:
            await self.initialize({})
        self._running = True

    async def stop(self) -> None:
        if self._handle is not None and self._compute is not None:
            try:
                await self._compute.release_model(self._handle)
            finally:
                self._handle = None
        self._running = False

    async def reset(self) -> None:
        self._threshold = self.DEFAULT_THRESHOLD

    async def configure(self, config: Dict[str, Any]) -> None:
        threshold = config.get("confidence_threshold")
        if threshold is not None:
            await self.set_confidence_threshold(float(threshold))

    async def process(self, input_data: DetectionInput) -> DetectionOutput:
        return await self.detect(input_data)

    @property
    def is_initialized(self) -> bool:
        return self._initialized

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def engine_id(self) -> str:
        return self.ENGINE_ID

    @property
    def engine_type(self) -> str:
        return "detection"

    async def detect(self, input_data: DetectionInput) -> DetectionOutput:
        """Run a real inference over the frame payload and map to the contract."""
        if self._handle is None:
            raise self._map_compute_error(
                RuntimeUnavailableError()
                if self._load_error is None
                else self._load_error
            )

        if input_data.frame_data is None:
            raise DetectionInputException(
                message="Real detection requires the DetectionInput.frame_data payload",
                engine_id=self.engine_id,
            )

        threshold = input_data.confidence_threshold
        if not 0.0 <= threshold <= 1.0:
            raise DetectionInputException(
                message=f"Invalid confidence threshold: {threshold}",
                engine_id=self.engine_id,
            )

        width, height = input_data.frame.width, input_data.frame.height
        if width < 1 or height < 1:
            raise DetectionInputException(
                message="Real detection requires frame width/height in the frame reference",
                engine_id=self.engine_id,
            )

        try:
            tensor = preprocess_frame(input_data.frame_data, width, height, self._input_size)
        except ValueError as exc:
            raise DetectionInputException(
                message=str(exc),
                engine_id=self.engine_id,
            )

        started = perf_counter()
        try:
            raw = await self._compute.infer(
                self._handle,
                tensor,
                {"confidence_threshold": threshold},
            )
        except Exception as exc:  # noqa: BLE001 - wraps any port failure
            raise self._map_compute_error(exc)
        latency_ms = (perf_counter() - started) * 1000

        return DetectionOutput(
            request_id=input_data.request_id,
            detected_objects=[],
            total_detections=0,
            frame_reference=input_data.frame,
            model_version=self.model_version,
            processing_time_ms=latency_ms,
            metadata={
                "decode": "pending",
                "model": self._model_id,
                "confidence_threshold": threshold,
                "decoder_note": (
                    "YOLOX raw 1x3549x85 -> contract decoder is pending; "
                    "real inference executed, no decoded detections yet"
                ),
            },
        )

    async def detect_batch(
        self,
        input_data: List[DetectionInput],
    ) -> List[DetectionOutput]:
        return [await self.detect(item) for item in input_data]

    async def get_supported_classes(self) -> List[str]:
        # Decoding is pending, so class ids cannot be mapped to labels yet.
        return []

    async def set_confidence_threshold(self, threshold: float) -> None:
        if not 0.0 <= threshold <= 1.0:
            raise DetectionInputException(
                message=f"Invalid confidence threshold: {threshold}",
                engine_id=self.engine_id,
            )
        self._threshold = threshold

    async def get_confidence_threshold(self) -> float:
        return self._threshold

    def _map_compute_error(self, exc: BaseException) -> DetectionException:
        if isinstance(exc, (ModelNotFoundError, InvalidModelFileError, RuntimeUnavailableError)):
            model_path = getattr(exc, "model_path", self._model_path)
            return DetectionModelNotFoundException(model_path, engine_id=self.engine_id)
        if isinstance(
            exc,
            (ProviderUnavailableError, ShapeMismatchError, ModelAlreadyLoadedError,
             UnknownModelHandleError, InferenceError, ComputeRuntimeAdapterError),
        ):
            return DetectionProcessingException(
                message=str(exc),
                engine_id=self.engine_id,
                details={"runtime_error": str(exc)},
            )
        return DetectionProcessingException(
            message=f"Compute runtime failed: {exc}",
            engine_id=self.engine_id,
            details={"runtime_error": str(exc)},
        )


def preprocess_frame(
    frame_data: bytes,
    width: int,
    height: int,
    input_size: Tuple[int, int],
) -> Any:
    """Convert raw frame bytes into a float32 NCHW tensor for the model.

    The payload is expected to be ``width * height * 3`` raw bytes
    (channels-last RGB). The frame is letterboxed to ``input_size`` with
    nearest-neighbour resizing using numpy only (no image library required),
    normalized to ``[0, 1]``, transposed to CHW, and batched to NCHW.

    Returns:
        An array of shape ``(1, 3, target_h, target_w)``, dtype ``float32``.
    """
    np = _get_np()
    if not isinstance(frame_data, bytes) or len(frame_data) == 0:
        raise ValueError("frame_data must be non-empty bytes")
    if width < 1 or height < 1:
        raise ValueError("frame width and height must be positive integers")
    expected = width * height * 3
    if len(frame_data) != expected:
        raise ValueError(
            f"frame_data length {len(frame_data)} does not match "
            f"{width}x{height}x3"
        )

    image = np.frombuffer(frame_data, dtype=np.uint8).reshape((height, width, 3))
    target_w, target_h = input_size
    letterboxed = _letterbox(image, target_w, target_h)
    tensor = letterboxed.astype(np.float32) / 255.0
    tensor = np.transpose(tensor, (2, 0, 1))
    tensor = tensor[np.newaxis, ...]
    return np.ascontiguousarray(tensor, dtype=np.float32)


def _letterbox(image: Any, target_w: int, target_h: int) -> Any:
    """Resize keeping aspect ratio and center-pad with the standard gray fill."""
    np = _get_np()
    height, width = image.shape[:2]
    scale = min(target_w / width, target_h / height)
    new_w = max(1, int(round(width * scale)))
    new_h = max(1, int(round(height * scale)))
    resized = _resize_nearest(image, new_w, new_h)

    canvas = np.full((target_h, target_w, 3), LETTERBOX_FILL, dtype=np.uint8)
    x0 = (target_w - new_w) // 2
    y0 = (target_h - new_h) // 2
    canvas[y0 : y0 + new_h, x0 : x0 + new_w] = resized
    return canvas


def _resize_nearest(image: Any, new_w: int, new_h: int) -> Any:
    """Nearest-neighbour resize by index sampling (deterministic, numpy-only)."""
    np = _get_np()
    height, width = image.shape[:2]
    rows = np.linspace(0, height - 1, new_h).round().astype(np.intp)
    cols = np.linspace(0, width - 1, new_w).round().astype(np.intp)
    return image[np.ix_(rows, cols)]