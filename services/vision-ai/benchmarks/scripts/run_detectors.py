"""Ejecuta las mediciones de detectores (tasks 4.2/4.3/4.4, 7.x).

Carga cada detector ONNX con ONNX Runtime (CPU base; OpenVINO si esta
disponible) y mide bajo el protocolo del harness: tamanho, RAM, carga,
inferencia, FPS, CPU, latencia p50/p95 sobre el conjunto minimo.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from benchlib.candidates import MODELS_DIR, DETECTORS  # noqa: E402
from benchlib.protocol import measure_times, timed  # noqa: E402
from benchlib.metrics import peak_ram_and_cpu  # noqa: E402
from benchlib.runner import (  # noqa: E402
    add_observation,
    add_run,
    load_results,
    save,
)

DEFAULT_INPUT_RESOLUTION = 640  # usado solo si el candidato no declara input_size
WARMUP = int(sys.argv[sys.argv.index("--warmup") + 1]) if "--warmup" in sys.argv else 3
REPETITIONS = int(sys.argv[sys.argv.index("--repetitions") + 1]) if "--repetitions" in sys.argv else 30

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "images"


def list_images() -> list[Path]:
    imgs = sorted(DATA_DIR.glob("*.png"))
    if not imgs:
        add_observation(_results(), f"No hay imagenes en {DATA_DIR}; ejecutar scripts/generate_dataset.py")
    return imgs


def _results():
    return load_results()


def load_preprocess(image: Image.Image, resolution: int) -> np.ndarray:
    img = image.convert("RGB").resize((resolution, resolution))
    arr = np.asarray(img, dtype=np.float32) / 255.0
    # NCHW
    arr = arr.transpose(2, 0, 1)[None]
    return arr


def available_providers() -> list[str]:
    import onnxruntime as ort

    provs = ort.get_available_providers()
    # Priorizamos OpenVINO si existe, sino CPU.
    if "OpenVINOExecutionProvider" in provs:
        return ["OpenVINOExecutionProvider", "CPUExecutionProvider"]
    return ["CPUExecutionProvider", "AzureExecutionProvider"]


def run_candidate(name: str, meta: dict) -> None:
    model_file = meta["file"]
    model_path = MODELS_DIR / model_file
    results = _results()
    if not model_path.exists():
        add_observation(
            results,
            f"Detector {name}: modelo ONNX no presente en {model_path}. "
            "Medicion omitida; pendiente de adquisicion de pesos.",
        )
        save(results)
        return

    providers = available_providers()
    ep = providers[0] if providers else "CPUExecutionProvider"
    print(f"== {name}: EP={ep} ==")

    try:
        import onnxruntime as ort

        session_load, load_ms = timed(
            lambda: ort.InferenceSession(str(model_path), providers=providers)
        )
    except Exception as exc:  # noqa: BLE001
        add_observation(
            results,
            f"Detector {name}: no pudo cargarse ({exc}). Desviacion documentada.",
        )
        save(results)
        return

    in_size = int(meta.get("input_size", DEFAULT_INPUT_RESOLUTION))
    run_metrics = {}
    images = list_images()
    if not images:
        return

    # Precalcular un lote fijo: una imagen.
    sample_img = Image.open(images[0])
    sample_tensor = load_preprocess(sample_img, in_size)

    def infer() -> None:
        session_load.run(None, {session_load.get_inputs()[0].name: sample_tensor})

    timed_metrics = measure_times(infer, warmup=WARMUP, repetitions=REPETITIONS)
    timed_metrics["load_ms"] = round(load_ms, 3)
    run_metrics.update(timed_metrics)

    ram = peak_ram_and_cpu(infer)
    run_metrics.update(ram)

    size_mb = model_path.stat().st_size / (1024 * 1024) if model_path.exists() else 0.0

    input_shapes = [list(i.shape) for i in session_load.get_inputs()]
    output_shapes = [list(o.shape) for o in session_load.get_outputs()]
    tag = "solo-benchmark — prohibido en producción" if meta.get("only_benchmark_reference") else ""
    run = {
        "candidate": name,
        "format": "ONNX",
        "size_mb": round(size_mb, 2),
        "input_resolution": f"{in_size}x{in_size}",
        "input_shape": input_shapes,
        "output_shape": output_shapes,
        "execution_provider": ep,
        "metrics": run_metrics,
        "tag": tag or None,
        "observaciones": tag or (meta.get("production")),
    }
    add_run(results, "detectors", run)
    if tag:
        add_observation(results, f"Detector {name}: {tag} (AGPL-3.0, solo referencia).")
    if meta.get("raw_onnx_inference_only"):
        add_observation(
            results,
            f"Detector {name}: salidas ONNX sin decode/NMS (postprocesado no implementado "
            "en el harness); tiempo = inferencia RAW ONNX.",
        )
    save(results)
    print(f"   p50={run_metrics['p50_ms']}ms p95={run_metrics['p95_ms']}ms "
          f"fps={run_metrics['fps']} ram={run_metrics['peak_ram_mb']}MB")


def main() -> None:
    for name, meta in DETECTORS.items():
        if not meta.get("mandatory") and not Path(MODELS_DIR / meta["file"]).exists():
            # Opcionales (referencia AGPL) solo si el modelo ya esta descargado.
            print(f"== {name}: omitido (opcional, modelo no presente) ==")
            continue
        run_candidate(name, meta)


if __name__ == "__main__":
    main()
