"""Model-runtime integration tests against the real YOLOX-Nano ONNX model.

Runs only when ``onnxruntime`` is installed (``pytest.importorskip``) and the
model file is present at ``benchmarks/models/yolox_nano.onnx`` (read-only; no
downloads, no network). The suite proved the real adapter can load the graph,
run inference producing the documented 1x3549x85 raw output, reuse the
session, validate providers, default to CPU, and never claim a GPU that is
not actually used.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from shared.ports import ComputeRuntimePort

from app.adapters.compute.onnx_runtime_adapter import (
    ProviderUnavailableError,
    UnknownModelHandleError,
    OnnxRuntimeComputeRuntimeAdapter,
)

ort = pytest.importorskip("onnxruntime")

MODEL_PATH = (
    Path(__file__).resolve().parents[2] / "benchmarks" / "models" / "yolox_nano.onnx"
)

pytestmark = [
    pytest.mark.integration,
    pytest.mark.asyncio,
    pytest.mark.skipif(
        not MODEL_PATH.exists(),
        reason="benchmarks/models/yolox_nano.onnx not present (read-only fixture)",
    ),
]

INPUT_SHAPE = (1, 3, 416, 416)


def _input_tensor() -> np.ndarray:
    return np.random.default_rng(7).random(INPUT_SHAPE, dtype=np.float32)


class TestLoading:
    async def test_implements_the_runtime_port_protocol(self) -> None:
        adapter = OnnxRuntimeComputeRuntimeAdapter()
        assert isinstance(adapter, ComputeRuntimePort)

    async def test_loads_real_model_and_stays_cpu(self) -> None:
        adapter = OnnxRuntimeComputeRuntimeAdapter()
        handle = adapter.load_model_sync("yolox-nano", str(MODEL_PATH))
        assert handle == "yolox-nano"
        assert len(adapter._sessions) == 1
        assert adapter.device_type == "cpu"
        assert adapter.available_device == "cpu:0"
        assert "gpu" not in adapter.device_type

    async def test_default_providers_are_cpu(self) -> None:
        adapter = OnnxRuntimeComputeRuntimeAdapter()
        assert adapter._providers == ["CPUExecutionProvider"]

    async def test_gpu_claim_requires_actual_cuda(self) -> None:
        adapter = OnnxRuntimeComputeRuntimeAdapter()
        if "CUDAExecutionProvider" not in ort.get_available_providers():
            pytest.skip("CUDA not available on this runner")
        handle = adapter.load_model_sync(
            "yolox-nano",
            str(MODEL_PATH),
            {"execution_providers": ["CUDAExecutionProvider"]},
        )
        assert handle == "yolox-nano"
        assert adapter.device_type == "gpu"
        assert "fp16" in adapter.supported_precision


class TestInference:
    async def test_infer_produces_documented_raw_shape(self) -> None:
        adapter = OnnxRuntimeComputeRuntimeAdapter()
        handle = adapter.load_model_sync("yolox-nano", str(MODEL_PATH))
        outputs = await adapter.infer(handle, _input_tensor())
        assert len(outputs) == 1
        assert outputs[0].shape == (1, 3549, 85), outputs[0].shape
        assert np.isfinite(outputs[0]).all()

    async def test_session_is_reused_across_calls(self) -> None:
        adapter = OnnxRuntimeComputeRuntimeAdapter()
        handle = adapter.load_model_sync("yolox-nano", str(MODEL_PATH))
        first = await adapter.infer(handle, _input_tensor())
        second = await adapter.infer(handle, _input_tensor())
        assert len(adapter._sessions) == 1
        assert first[0].shape == second[0].shape
        assert np.allclose(first[0], second[0], rtol=0.0, atol=0.0)

    async def test_release_clears_session(self) -> None:
        adapter = OnnxRuntimeComputeRuntimeAdapter()
        handle = adapter.load_model_sync("yolox-nano", str(MODEL_PATH))
        await adapter.release_model(handle)
        assert adapter._sessions == {}
        with pytest.raises(UnknownModelHandleError):
            await adapter.infer(handle, _input_tensor())


class TestProviderValidation:
    async def test_unknown_provider_rejected(self) -> None:
        adapter = OnnxRuntimeComputeRuntimeAdapter(
            providers=["NoSuchExecutionProvider"],
        )
        with pytest.raises(ProviderUnavailableError):
            adapter.load_model_sync("bad", str(MODEL_PATH))