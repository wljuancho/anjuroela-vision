"""Server and Android inference adapters without a concrete ML runtime."""

from dataclasses import dataclass, field
from time import perf_counter
from typing import Any, Dict, List, Optional

from shared.ports import ComputeRuntimePort

from app.engines.inference.contracts.dto import InferenceInput, InferenceOutput
from app.engines.inference.contracts.interfaces import IInferenceEngine


@dataclass(frozen=True)
class InferenceModelDescriptor:
    """Model metadata kept outside the runtime implementation."""

    model_name: str
    model_path: str
    model_version: str
    checksum: str = ""
    resource_requirements: Dict[str, Any] = field(default_factory=dict)


class _RuntimeInferenceAdapter(IInferenceEngine):
    """Common adapter behavior shared by server and local runtimes."""

    def __init__(self, runtime: ComputeRuntimePort, mode: str) -> None:
        self._runtime = runtime
        self._mode = mode
        self._models: Dict[str, tuple[InferenceModelDescriptor, str]] = {}
        self._initialized = False
        self._running = False

    async def initialize(self, config: Dict[str, Any]) -> None:
        self._initialized = True

    async def start(self) -> None:
        if not self._initialized:
            await self.initialize({})
        self._running = True

    async def stop(self) -> None:
        self._running = False

    async def reset(self) -> None:
        self._models.clear()

    async def configure(self, config: Dict[str, Any]) -> None:
        return None

    async def process(self, input_data: InferenceInput) -> InferenceOutput:
        return await self.infer(input_data)

    @property
    def is_initialized(self) -> bool:
        return self._initialized

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def engine_id(self) -> str:
        return f"{self._mode}-inference-1"

    @property
    def engine_type(self) -> str:
        return "inference"

    async def infer(self, input_data: InferenceInput) -> InferenceOutput:
        if input_data.model_name not in self._models:
            raise ValueError(f"Model is not loaded: {input_data.model_name}")
        if input_data.input_data is None:
            raise ValueError("Inference input_data must not be empty")

        descriptor, handle = self._models[input_data.model_name]
        started = perf_counter()
        raw_result = await self._runtime.infer(
            handle,
            input_data.input_data,
            input_data.parameters,
        )
        latency_ms = (perf_counter() - started) * 1000
        predictions = raw_result if isinstance(raw_result, list) else [raw_result]
        return InferenceOutput(
            request_id=input_data.request_id,
            predictions=predictions,
            model_name=descriptor.model_name,
            model_version=descriptor.model_version,
            latency_ms=latency_ms,
            metadata={"backend": self._mode, "offline": self._mode == "android"},
        )

    async def load_model(
        self,
        model_name: str,
        model_path: str,
        config: Optional[Dict[str, Any]] = None,
    ) -> None:
        options = config or {}
        descriptor = InferenceModelDescriptor(
            model_name=model_name,
            model_path=model_path,
            model_version=str(options.get("model_version", "")),
            checksum=str(options.get("checksum", "")),
            resource_requirements=options.get("resource_requirements", {}),
        )
        handle = await self._runtime.load_model(model_name, model_path, options)
        self._models[model_name] = (descriptor, handle)

    async def unload_model(self, model_name: str) -> None:
        descriptor, handle = self._models.pop(model_name)
        await self._runtime.release_model(handle)

    async def get_loaded_models(self) -> List[str]:
        return list(self._models)

    async def get_model_info(self, model_name: str) -> Optional[Dict[str, Any]]:
        loaded = self._models.get(model_name)
        if loaded is None:
            return None
        descriptor, _ = loaded
        return {
            "model_name": descriptor.model_name,
            "model_path": descriptor.model_path,
            "model_version": descriptor.model_version,
            "checksum": descriptor.checksum,
            "backend": self._mode,
        }

    async def warmup(self, model_name: str, input_shape: Optional[List[int]] = None) -> None:
        return None

    async def get_performance_metrics(self, model_name: str) -> Dict[str, float]:
        return {"loaded": float(model_name in self._models)}


class ServerInferenceAdapter(_RuntimeInferenceAdapter):
    """Inference adapter for online server execution."""

    def __init__(self, runtime: ComputeRuntimePort) -> None:
        super().__init__(runtime, "server")


class AndroidInferenceAdapter(_RuntimeInferenceAdapter):
    """Inference adapter for local offline Android execution."""

    def __init__(self, runtime: ComputeRuntimePort) -> None:
        super().__init__(runtime, "android")