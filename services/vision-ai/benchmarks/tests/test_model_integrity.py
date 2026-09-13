"""Integridad del benchmark de vision IA (Fase 3).

Verifica que lo adquirido en models/ coincide con la procedencia registrada en
models/provenance.yaml, que el registro de candidatos (benchlib/candidates.py)
esta sincronizado y que el reporte de validacion refleja un grafo OK.

Los ONNX se tratan como datos inertes: solo se leen (hash) y se inspeccionan
con `onnx` / `onnxruntime` para validar shapes de entrada y carga en CPU.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest
import yaml

from benchlib.candidates import EMBEDDERS, MODELS_DIR

PROVENANCE_PATH = MODELS_DIR / "provenance.yaml"
REPORT_PATH = MODELS_DIR.parent / "reports" / "model_validation.md"

ADQUIRIDOS = ["yolox-nano", "pp-picodet", "dino-v2-vits14"]


def _sha256_digest(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_provenance() -> dict:
    assert PROVENANCE_PATH.exists(), "models/provenance.yaml no existe"
    with open(PROVENANCE_PATH, encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return {m["candidate"]: m for m in data["models"]}


@pytest.fixture(scope="module")
def provenance() -> dict:
    return _load_provenance()


@pytest.mark.parametrize("candidate", ADQUIRIDOS)
def test_provenance_registra_todos_los_adquiridos(provenance, candidate):
    entry = provenance.get(candidate)
    assert entry is not None, f"candidate {candidate} ausente en provenance.yaml"
    assert entry.get("archivo_local")
    assert entry.get("url")
    assert entry.get("sha256")
    assert entry.get("tamano_bytes") and entry["tamano_bytes"] > 0
    assert entry.get("fecha_adquisicion")


@pytest.mark.parametrize("candidate", ADQUIRIDOS)
def test_archivo_existe_con_tamano_y_sha256(provenance, candidate):
    entry = provenance[candidate]
    path = MODELS_DIR / Path(entry["archivo_local"]).name
    assert path.exists(), f"falta el archivo de {candidate}"
    assert path.stat().st_size == entry["tamano_bytes"], (
        f"{candidate}: tamano difiere de provenance.yaml"
    )
    assert _sha256_digest(path) == entry["sha256"], (
        f"{candidate}: SHA-256 no coincide con provenance.yaml"
    )


def test_candidates_sincronizado_con_provenance(provenance):
    from benchlib.candidates import DETECTORS

    all_candidates = {**DETECTORS, **EMBEDDERS}
    for candidate, entry in provenance.items():
        meta = all_candidates.get(candidate)
        assert meta is not None, f"{candidate}: falta en candidates.py"
        assert meta["file"] == Path(entry["archivo_local"]).name, (
            f"{candidate}: nombre de archivo difiere"
        )
        assert meta["source_url"] == entry["url"], f"{candidate}: source_url difiere"
        assert abs(meta["size_mb"] - entry["tamano_mb"]) < 0.01, (
            f"{candidate}: size_mb no sincronizado"
        )


@pytest.mark.parametrize(
    "candidate, expected",
    [
        ("yolox-nano", 416),
        ("pp-picodet", 320),
        ("dino-v2-vits14", 224),
    ],
)
def test_input_size_de_grafo_coincide_con_candidates(candidate, expected):
    import onnx

    from benchlib.candidates import all_candidates

    meta = all_candidates()[candidate]
    path = MODELS_DIR / meta["file"]
    assert path.exists(), f"falta el archivo de {candidate}"
    model = onnx.load(str(path))
    for vi in model.graph.input:
        shape = [d.dim_value for d in vi.type.tensor_type.shape.dim]
        if len(shape) == 4 and shape[1] == 3:
            assert shape[2] == expected and shape[3] == expected, (
                f"{candidate}: input real {shape}, esperado 1x3x{expected}x{expected}"
            )
            break
    else:
        pytest.fail(f"{candidate}: no se encontro input de imagen NCHW")


@pytest.mark.parametrize("candidate", ADQUIRIDOS)
def test_session_carga_en_cpu(provenance, candidate):
    import onnxruntime as ort

    ort.set_default_logger_severity(3)
    entry = provenance[candidate]
    path = MODELS_DIR / Path(entry["archivo_local"]).name
    ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])


def test_reporte_de_validacion_refleja_estado_ok():
    assert REPORT_PATH.exists(), "reports/model_validation.md no existe"
    text = REPORT_PATH.read_text(encoding="utf-8")
    assert "| YOLOX-Nano | OK |" in text
    assert "| PP-PicoDet-S-320 | OK |" in text
    assert "| DINOv2 ViT-S/14 | OK |" in text