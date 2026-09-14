"""Genera el informe final consolidado (tasks 8.1, 9.1, 9.2, 10.1, 10.2).

Rellena `results.json` con:
- fichas de licencia por candidato (9.1)
- evaluacion de costos (9.2)
- notas de portabilidad Android documentales (8.1)
Y genera el informe Markdown final con la tabla comparativa (10.x) e incluye
la advertencia BENCHMARK != PRODUCCION.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from benchlib.android_notes import ANDROID_NOTES  # noqa: E402
from benchlib.candidates import license_cards  # noqa: E402
from benchlib.runner import (  # noqa: E402
    REPORT_PATH,
    RESULTS_PATH,
    add_license,
    load_results,
    save,
)


def main() -> None:
    results = load_results()

    # 9.1 Ficha de licencia por candidato.
    for name, card in license_cards().items():
        add_license(results, name, card)

    # 8.1 Notas de portabilidad Android documentales.
    for name, notes in ANDROID_NOTES.items():
        results.setdefault("android_portability", {})[name] = notes

    # 9.2 Evaluacion de costos (ya seteada por defecto; refuerzo con nota).
    results.setdefault("costs", {})
    results["costs"].update(
        {
            "economic_model": "open-source",
            "uses_cloud": False,
            "vector_servers": False,
            "local_execution": True,
            "note": "Todo open source, gratuito y ejecucion local. Sin APIs comerciales, "
            "SaaS, cloud ni servidores vectoriales dedicados.",
        }
    )

    # 7.2 Viabilidad de OpenVINO Execution Provider (constatado en esta maquina).
    try:
        import onnxruntime as ort

        provs = ort.get_available_providers()
        results["environment"]["execution_providers_available"] = provs
        if "OpenVINOExecutionProvider" not in provs:
            results.setdefault("observations", []).append(
                "OpenVINO Execution Provider NO disponible en este entorno "
                f"(providers disponibles: {', '.join(provs)}). Se usa fallback CPU de "
                "ONNX Runtime garantizado; la no viabilidad queda documentada sin "
                "descartar ningun candidato."
            )
        else:
            results["environment"]["openvino_viable"] = True
    except Exception as exc:  # pragma: no cover
        results["environment"]["execution_providers_available"] = str(exc)

    # 5.3 Candidata de embedding ligera documentada.
    results["environment"].setdefault("candidate_additions", []).append(
        "mobilenet-v3-large: candidata adicional documentada (task 5.3), claramente "
        "mas ligera que CLIP ViT-B/32 (151MB) y DINOv2 ViT-S/14 (82.63MB reales en "
        "ONNX); 1280-dim (reducible a 512); Apache-2.0; idonea para CPU/edge y "
        "ONNX->TFLite/LiteRT."
    )

    # Detectar candidatos sin medicion (pendientes de adquisicion) para observaciones.
    measured_det = set()
    for name, runs in results.get("detectors", {}).items():
        if runs:
            measured_det.add(name)
    missing_det = [n for n in ["yolox-nano", "rtmdet-tiny", "pp-picodet"] if n not in measured_det]
    if missing_det:
        results.setdefault("observations", []).append(
            "Detectores sin medicion ejecutada (pendientes de adquisicion de pesos "
            f"ONNX): {', '.join(missing_det)}. El harness esta listo para ejecutarlos "
            "al disponer de los modelos (scripts/run_detectors.py)."
        )

    save(results)
    print(f"Informe final generado en {REPORT_PATH}")
    print(f"Esquema results.json actualizado en {RESULTS_PATH}")


if __name__ == "__main__":
    main()
