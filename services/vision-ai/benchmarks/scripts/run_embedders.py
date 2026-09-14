"""Ejecuta las mediciones de embedders (tasks 5.1/5.2, 7.x).

Carga cada embedder ONNX con ONNX Runtime (CPU base; OpenVINO si existe) y
mide sobre crops del conjunto minimo: dimensiones del embedding, tamanho,
tiempo de inferencia, RAM, latencia p50/p95.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from benchlib.candidates import MODELS_DIR, EMBEDDERS  # noqa: E402
from benchlib.metrics import peak_ram_and_cpu  # noqa: E402
from benchlib.protocol import measure_times, timed  # noqa: E402
from benchlib.runner import (  # noqa: E402
    add_observation,
    add_run,
    load_results,
    save,
)

WARMUP = int(sys.argv[sys.argv.index("--warmup") + 1]) if "--warmup" in sys.argv else 3
REPETITIONS = int(sys.argv[sys.argv.index("--repetitions") + 1]) if "--repetitions" in sys.argv else 30

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "images"


def _results():
    return load_results()


def available_providers() -> list[str]:
    try:
        import onnxruntime as ort

        provs = ort.get_available_providers()
    except Exception:  # pragma: no cover
        provs = []
    if "OpenVINOExecutionProvider" in provs:
        return ["OpenVINOExecutionProvider", "CPUExecutionProvider"]
    return ["CPUExecutionProvider", "AzureExecutionProvider"]


def run_candidate(name: str, meta: dict) -> None:
    model_path = MODELS_DIR / meta["file"]
    results = _results()
    if not model_path.exists():
        add_observation(
            results,
            f"Embedder {name}: modelo ONNX no presente en {model_path}. "
            "Medicion omitida; pendiente de adquisicion de pesos.",
        )
        save(results)
        return

    providers = available_providers()
    ep = providers[0] if providers else "CPUExecutionProvider"
    print(f"== {name}: EP={ep} ==")

    try:
        import onnxruntime as ort

        session, load_ms = timed(
            lambda: ort.InferenceSession(str(model_path), providers=providers)
        )
    except Exception as exc:  # noqa: BLE001
        add_observation(
            results,
            f"Embedder {name}: no pudo cargarse ({exc}). Desviacion documentada.",
        )
        save(results)
        return

    iname = session.get_inputs()[0].name
    input_shape = session.get_inputs()[0].shape
    in_size = meta.get("input_size", 224)
    img = Image.open(sorted(DATA_DIR.glob("*.png"))[0]).convert("RGB").resize((in_size, in_size))
    tensor = (np.asarray(img, dtype=np.float32) / 255.0).transpose(2, 0, 1)[None]

    def infer() -> None:
        session.run(None, {iname: tensor})

    timed_metrics = measure_times(infer, warmup=WARMUP, repetitions=REPETITIONS)
    timed_metrics["load_ms"] = round(load_ms, 3)
    ram = peak_ram_and_cpu(infer)
    timed_metrics.update(ram)

    # Validación de la salida del embedding (dims esperadas + finitud).
    expected_dim = int(meta.get("embedding_dim", 0))
    odim = 0
    valid = None
    output_shape = None
    try:
        out = np.asarray(session.run(None, {iname: tensor})[0])
        output_shape = list(out.shape)
        odim = int(out.shape[-1])
        valid = bool(
            out.shape[0] == 1
            and odim == expected_dim
            and np.all(np.isfinite(out))
            and out.size > 0
        )
        if not valid:
            add_observation(
                results,
                f"Embedder {name}: salida inesperada (shape={output_shape}, "
                f"esperada dim={expected_dim}): verificar artefacto/posprocesado.",
            )
    except Exception as exc:  # pragma: no cover
        valid = False
        add_observation(
            results,
            f"Embedder {name}: no pudo validarse la salida ({exc}). "
            "Desviacion documentada.",
        )
        odim = expected_dim

    size_mb = model_path.stat().st_size / (1024 * 1024) if model_path.exists() else 0.0
    run = {
        "candidate": name,
        "format": "ONNX",
        "size_mb": round(size_mb, 2),
        "embedding_dim": odim,
        "output_shape": output_shape,
        "embedding_valid": valid,
        "input_resolution": f"{in_size}x{in_size}",
        "input_shape": [list(i.shape) for i in session.get_inputs()],
        "execution_provider": ep,
        "metrics": timed_metrics,
        "observaciones": None,
    }
    add_run(results, "embedders", run)
    save(results)
    print(f"   dim={odim} valid={valid} p50={timed_metrics['p50_ms']}ms "
          f"p95={timed_metrics['p95_ms']}ms ram={timed_metrics['peak_ram_mb']}MB")


def main() -> None:
    for name, meta in EMBEDDERS.items():
        run_candidate(name, meta)


if __name__ == "__main__":
    main()
