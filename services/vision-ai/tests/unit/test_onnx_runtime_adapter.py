"""Unit tests for ``OnnxRuntimeComputeRuntimeAdapter`` error paths.

These run without any real ``onnxruntime`` session: the module's lazy
``_get_ort()`` loader is monkeypatched with a fake, so every validation
branch (missing package, missing/mistyped model file, unavailable provider,
shape mismatch, duplicate load, unknown handle, runtime failure) is exercised
deterministically on any venv.
"""

from __future__ import annotations

import numpy as np
import pytest

from app.adapters.compute.onnx_runtime_adapter import (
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

pytestmark = pytest.mark.unit


class FakeTensor:
    def __init__(self, name: str, shape) -> None:
        self.name = name
        self.shape = tuple(shape)


class FakeSession:
    def __init__(
        self,
        input_shape=(1, 3, 416, 416),
        output_shape=(1, 3549, 85),
        providers=("CPUExecutionProvider",),
        fail_infer: bool = False,
    ) -> None:
        self._providers = list(providers)
        self._inputs = [FakeTensor("images", input_shape)]
        self._outputs = [FakeTensor("output", output_shape)]
        self.fail_infer = fail_infer

    def get_providers(self):
        return list(self._providers)

    def get_inputs(self):
        return list(self._inputs)

    def get_outputs(self):
        return list(self._outputs)

    def run(self, output_names, feeds):
        if self.fail_infer:
            raise RuntimeError("inference exploded")
        return [np.zeros((1, 3549, 85), dtype=np.float32)]


class FakeOrt:
    def __init__(self, available=("CPUExecutionProvider",), session_factory=None):
        self._available = list(available)
        self._session_factory = session_factory or (lambda providers: FakeSession(providers=providers))
        self.last_providers = None

    def get_available_providers(self):
        return list(self._available)

    def InferenceSession(self, model_path, providers=None, sess_options=None):
        self.last_providers = list(providers or ["CPUExecutionProvider"])
        return self._session_factory(self.last_providers)


@pytest.fixture
def onnx_file(tmp_path):
    path = tmp_path / "model.onnx"
    path.write_bytes(b"dummy")
    return str(path)


def _use_fake_ort(monkeypatch, ort: FakeOrt) -> FakeOrt:
    monkeypatch.setattr(
        "app.adapters.compute.onnx_runtime_adapter._get_ort", lambda: ort
    )
    return ort


def _adapter(**kwargs) -> OnnxRuntimeComputeRuntimeAdapter:
    return OnnxRuntimeComputeRuntimeAdapter(**kwargs)


class TestLoadErrors:
    def test_runtime_unavailable_raises_typed_error(self, monkeypatch) -> None:
        monkeypatch.setattr(
            "app.adapters.compute.onnx_runtime_adapter._get_ort", lambda: None
        )
        adapter = _adapter()
        with pytest.raises(RuntimeUnavailableError):
            adapter.load_model_sync("m", "model.onnx")

    def test_missing_file_raises_model_not_found(self, monkeypatch, onnx_file) -> None:
        _use_fake_ort(monkeypatch, FakeOrt())
        adapter = _adapter()
        with pytest.raises(ModelNotFoundError) as exc:
            adapter.load_model_sync("m", "nope.onnx")
        assert exc.value.model_path == "nope.onnx"

    def test_non_onnx_extension_raises(self, monkeypatch, tmp_path) -> None:
        _use_fake_ort(monkeypatch, FakeOrt())
        model = tmp_path / "model.txt"
        model.write_text("not onnx")
        adapter = _adapter()
        with pytest.raises(InvalidModelFileError):
            adapter.load_model_sync("m", str(model))

    def test_unavailable_provider_raises(self, monkeypatch, onnx_file) -> None:
        _use_fake_ort(monkeypatch, FakeOrt(available=["CPUExecutionProvider"]))
        adapter = _adapter(providers=["CUDAExecutionProvider"])
        with pytest.raises(ProviderUnavailableError) as exc:
            adapter.load_model_sync("m", onnx_file)
        assert exc.value.missing == ["CUDAExecutionProvider"]
        assert "CPUExecutionProvider" in exc.value.available

    def test_shape_mismatch_raises(self, monkeypatch, onnx_file) -> None:
        ort = FakeOrt(
            session_factory=lambda p: FakeSession(input_shape=(1, 3, 640, 640), providers=p)
        )
        _use_fake_ort(monkeypatch, ort)
        adapter = _adapter()
        with pytest.raises(ShapeMismatchError) as exc:
            adapter.load_model_sync("m", onnx_file)
        assert exc.value.tensor_name == "images"

    def test_duplicate_load_raises(self, monkeypatch, onnx_file) -> None:
        _use_fake_ort(monkeypatch, FakeOrt())
        adapter = _adapter()
        assert adapter.load_model_sync("m", onnx_file) == "m"
        with pytest.raises(ModelAlreadyLoadedError):
            adapter.load_model_sync("m", onnx_file)
        assert len(adapter._sessions) == 1


class TestCapabilities:
    def test_defaults_are_cpu_and_never_claim_gpu(self) -> None:
        adapter = _adapter()
        assert adapter.device_type == "cpu"
        assert adapter.available_device == "cpu:0"
        assert adapter.supported_precision == ["fp32"]

    def test_cpu_after_cpu_only_load(self, monkeypatch, onnx_file) -> None:
        _use_fake_ort(monkeypatch, FakeOrt())
        adapter = _adapter()
        adapter.load_model_sync("m", onnx_file)
        assert adapter.device_type == "cpu"
        assert adapter.available_device == "cpu:0"
        assert adapter.supported_precision == ["fp32"]

    def test_gpu_reported_only_when_used(self, monkeypatch, onnx_file) -> None:
        _use_fake_ort(
            monkeypatch,
            FakeOrt(available=["CPUExecutionProvider", "CUDAExecutionProvider"]),
        )
        adapter = _adapter(providers=["CUDAExecutionProvider"])
        adapter.load_model_sync("m", onnx_file)
        assert adapter.device_type == "gpu"
        assert adapter.available_device == "gpu:0"
        assert adapter.supported_precision == ["fp32", "fp16"]


class TestInference:
    @pytest.mark.asyncio
    async def test_unknown_handle_raises(self, monkeypatch) -> None:
        _use_fake_ort(monkeypatch, FakeOrt())
        adapter = _adapter()
        with pytest.raises(UnknownModelHandleError):
            await adapter.infer("nope", np.zeros((1, 3, 416, 416), dtype=np.float32))

    @pytest.mark.asyncio
    async def test_non_ndarray_input_raises(self, monkeypatch, onnx_file) -> None:
        _use_fake_ort(monkeypatch, FakeOrt())
        adapter = _adapter()
        handle = adapter.load_model_sync("m", onnx_file)
        with pytest.raises(InferenceError):
            await adapter.infer(handle, [[0.0, 1.0]])

    @pytest.mark.asyncio
    async def test_runtime_failure_is_wrapped(self, monkeypatch, onnx_file) -> None:
        ort = FakeOrt(session_factory=lambda p: FakeSession(providers=p, fail_infer=True))
        _use_fake_ort(monkeypatch, ort)
        adapter = _adapter()
        handle = adapter.load_model_sync("m", onnx_file)
        with pytest.raises(InferenceError) as exc:
            await adapter.infer(handle, np.zeros((1, 3, 416, 416), dtype=np.float32))
        assert isinstance(exc.value.cause, RuntimeError)

    @pytest.mark.asyncio
    async def test_successful_infer_returns_raw_output(self, monkeypatch, onnx_file) -> None:
        _use_fake_ort(monkeypatch, FakeOrt())
        adapter = _adapter()
        handle = adapter.load_model_sync("m", onnx_file)
        outputs = await adapter.infer(
            handle, np.zeros((1, 3, 416, 416), dtype=np.float32)
        )
        assert len(outputs) == 1
        assert outputs[0].shape == (1, 3549, 85)

    @pytest.mark.asyncio
    async def test_release_drops_session_and_unknown_raises_later(self, monkeypatch, onnx_file) -> None:
        _use_fake_ort(monkeypatch, FakeOrt())
        adapter = _adapter()
        handle = adapter.load_model_sync("m", onnx_file)
        with pytest.raises(UnknownModelHandleError):
            await adapter.release_model("other")
        await adapter.release_model(handle)
        assert adapter._sessions == {}
        with pytest.raises(UnknownModelHandleError):
            await adapter.infer(handle, np.zeros((1, 3, 416, 416), dtype=np.float32))


class TestAsyncLoad:
    @pytest.mark.asyncio
    async def test_async_load_delegates_to_sync(self, monkeypatch, onnx_file) -> None:
        _use_fake_ort(monkeypatch, FakeOrt())
        adapter = _adapter()
        handle = await adapter.load_model("m", onnx_file)
        assert handle == "m"
        assert len(adapter._sessions) == 1
        assert adapter._used_providers == ["CPUExecutionProvider"]