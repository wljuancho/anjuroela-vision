"""Unit tests for runtime-neutral inference and catalog adapters."""

from typing import Any, Dict, Optional

import pytest

from app.adapters.catalog import CatalogVisualEntry, InMemoryVisualCatalog
from app.adapters.inference import AndroidInferenceAdapter, ServerInferenceAdapter
from app.engines.inference.contracts.dto import InferenceInput

pytestmark = pytest.mark.unit


class FakeComputeRuntime:
    device_type = "cpu"
    available_device = "cpu"
    supported_precision = ["fp32"]

    async def load_model(
        self,
        model_id: str,
        model_path: str,
        options: Optional[dict[str, Any]] = None,
    ) -> str:
        return f"handle:{model_id}"

    async def infer(
        self,
        model_handle: str,
        input_data: Any,
        params: Optional[dict[str, Any]] = None,
    ) -> Any:
        return [{"handle": model_handle, "input": input_data}]

    async def release_model(self, model_handle: str) -> None:
        return None


@pytest.mark.asyncio
async def test_server_adapter_preserves_model_version_and_latency() -> None:
    adapter = ServerInferenceAdapter(FakeComputeRuntime())
    await adapter.load_model("detector", "detector.bin", {"model_version": "v1"})

    output = await adapter.infer(
        InferenceInput(model_name="detector", input_data=b"frame")
    )

    assert output.model_version == "v1"
    assert output.latency_ms >= 0
    assert output.metadata["backend"] == "server"


@pytest.mark.asyncio
async def test_android_adapter_marks_local_execution() -> None:
    adapter = AndroidInferenceAdapter(FakeComputeRuntime())
    await adapter.load_model("detector", "detector.bin")

    output = await adapter.infer(
        InferenceInput(model_name="detector", input_data=b"frame")
    )

    assert output.metadata["backend"] == "android"
    assert output.metadata["offline"] is True


def test_visual_catalog_supports_versioned_top_k_search() -> None:
    catalog = InMemoryVisualCatalog()
    catalog.upsert(CatalogVisualEntry("REF-A", [1.0, 0.0], "v1"))
    catalog.upsert(CatalogVisualEntry("REF-B", [0.0, 1.0], "v1"))
    catalog.upsert(CatalogVisualEntry("REF-C", [1.0, 0.0], "v2"))

    candidates = catalog.search([1.0, 0.0], "v1", top_k=1)

    assert [candidate.reference_id for candidate in candidates] == ["REF-A"]