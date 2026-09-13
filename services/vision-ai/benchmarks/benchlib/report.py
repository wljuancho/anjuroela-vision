"""Generador de informe Markdown a partir de `results.json` (task 3.3/10).

Consolida las metricas crudas en una tabla comparativa unica por familia
(detectores y embedders), incluye licencias/costos/portabilidad Android y la
advertencia BENCHMARK != PRODUCCION.
"""

from __future__ import annotations

import datetime
import os
from typing import Any


def _row_from_run(run: dict) -> dict[str, Any]:
    """Extrae una fila de tabla estandar desde una corrida cruda."""
    m = run.get("metrics", {})
    return {
        "modelo": run.get("candidate", "?"),
        "tamano_mb": run.get("size_mb", 0.0),
        "formato": run.get("format", "ONNX"),
        "ram_pico_mb": m.get("peak_ram_mb", 0.0),
        "load_ms": m.get("load_ms", 0.0),
        "p50_ms": m.get("p50_ms", 0.0),
        "p95_ms": m.get("p95_ms", 0.0),
        "fps": m.get("fps", 0.0),
        "cpu_percent": m.get("cpu_percent", 0.0),
        "ep": run.get("execution_provider", "CPU"),
        "observaciones": run.get("observaciones", ""),
    }


def _md_table(rows: list[dict], headers: list[str]) -> str:
    if not rows:
        return "_sin datos_"
    col_keys = {
        "modelo": "modelo",
        "tamano_mb": "tamano_mb",
        "formato": "formato",
        "ram_pico_mb": "ram_pico_mb",
        "load_ms": "load_ms",
        "p50_ms": "p50_ms",
        "p95_ms": "p95_ms",
        "fps": "fps",
        "cpu_percent": "cpu_percent",
        "ep": "ep",
        "observaciones": "observaciones",
        "dims": "dims",
        "licencia": "licencia",
        "android": "android",
    }
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        cells = []
        for h in headers:
            key = col_keys.get(h, h)
            v = r.get(key, "")
            if isinstance(v, float):
                cells.append(f"{v:.2f}")
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _detector_table(results: dict) -> str:
    rows = []
    for name, runs in results.get("detectors", {}).items():
        for run in runs:
            row = _row_from_run(run)
            lic = results.get("licenses", {}).get(name, {})
            row["licencia"] = lic.get("license", "?")
            row["android"] = lic.get("android_compat", "investigar")
            rows.append(row)
    return _md_table(rows, ["modelo", "tamano_mb", "ram_pico_mb", "load_ms", "p50_ms", "p95_ms", "fps", "cpu_percent", "ep", "licencia", "observaciones"])


def _embedder_table(results: dict) -> str:
    rows = []
    for name, runs in results.get("embedders", {}).items():
        for run in runs:
            row = _row_from_run(run)
            row["dims"] = run.get("embedding_dim", 0)
            lic = results.get("licenses", {}).get(name, {})
            row["licencia"] = lic.get("license", "?")
            row["android"] = lic.get("android_compat", "investigar")
            rows.append(row)
    return _md_table(rows, ["modelo", "tamano_mb", "dims", "ram_pico_mb", "p50_ms", "p95_ms", "fps", "cpu_percent", "ep", "licencia", "observaciones"])


def _vector_table(results: dict) -> str:
    rows = []
    for name, runs in results.get("vector_search", {}).items():
        for run in runs:
            m = run.get("metrics", {})
            rows.append(
                {
                    "modelo": run.get("candidate", name),
                    "refs": run.get("references", 0),
                    "queries": run.get("queries", 0),
                    "topk": run.get("top_k", 0),
                    "sim": run.get("similarity", "dot"),
                    "time_ms": m.get("mean_ms", 0.0),
                    "ram_pico_mb": m.get("peak_ram_mb", 0.0),
                    "observaciones": run.get("observaciones", ""),
                }
            )
    return _md_table(rows, ["modelo", "refs", "queries", "topk", "sim", "time_ms", "ram_pico_mb", "observaciones"])


def _license_section(results: dict) -> str:
    lines = ["## Licencias por candidato\n"]
    if not results.get("licenses"):
        lines.append("_sin datos_")
        return "\n".join(lines)
    for name, lic in results.get("licenses", {}).items():
        lines.append(f"### {name}\n")
        for key, val in lic.items():
            lines.append(f"- **{key.replace('_', ' ')}**: {val}")
        lines.append("")
    return "\n".join(lines)


def build_report(results: dict) -> str:
    """Genera el informe Markdown a partir del dict results completo."""
    env = results.get("environment", {})
    generated = results.get("generated_at") or datetime.datetime.utcnow().isoformat()
    lines: list[str] = []
    lines.append("# Informe de Benchmark de Vision IA — ETAPA 0\n")
    lines.append("> **ADVERTENCIA: BENCHMARK != PRODUCCIÓN.**")
    lines.append("> Este informe compara candidatos en hardware de desarrollo (i5-1135G7, 8 GB RAM, Iris Xe).")
    lines.append("> No representa precisión ni desempeño de producción y **no proclama ganador definitivo**.")
    lines.append("")
    lines.append(f"- Generado: `{generated}`")
    lines.append(f"- Python: `{env.get('python', '?')}` · ONNX Runtime: `{env.get('onnxruntime', '?')}`")
    lines.append(f"- CPU: `{env.get('cpu_name', '?')}` · RAM total: `{env.get('ram_total_mb', 0):.0f} MB`")
    lines.append(f"- Plataforma: `{env.get('platform', '?')}`")
    lines.append("")

    lines.append("## Metodología\n")
    protocol = results.get("protocol", {})
    lines.append(f"- Calentamiento fijo: `{protocol.get('warmup', 3)}` repeticiones.")
    lines.append(f"- N repeticiones: `{protocol.get('repetitions', 30)}` por candidato.")
    lines.append(f"- Resolución de entrada: `{protocol.get('input_resolution', '640x640')}`.")
    lines.append("- Latencia p50/p95 por percentiles; RAM pico y CPU vía `psutil`.")
    lines.append("- Reproducible: scripts + parámetros registrados en `results.json`.")
    lines.append("")

    lines.append("## Detectores\n")
    lines.append(_detector_table(results))
    lines.append("")

    lines.append("## Embedders\n")
    lines.append(_embedder_table(results))
    lines.append("")

    lines.append("## Vector Search (simulada, proceso/CPU)\n")
    lines.append(_vector_table(results))
    lines.append("")

    obs = results.get("observations", [])
    lines.append("## Observaciones / Desviaciones de protocolo\n")
    if obs:
        for o in obs:
            lines.append(f"- {o}")
    else:
        lines.append("_Ninguna_")
    lines.append("")

    lines.append(_license_section(results))

    costs = results.get("costs", {})
    lines.append("## Costos\n")
    if costs:
        lines.append(f"- Modelo económico: `{costs.get('economic_model', 'open-source')}`")
        lines.append(f"- APIs comerciales/cloud: `{'sí' if costs.get('uses_cloud', False) else 'no'}`")
        lines.append(f"- Servidores vectoriales: `{'sí' if costs.get('vector_servers', False) else 'no'}`")
        lines.append(f"- Ejecución local: `{'sí' if costs.get('local_execution', True) else 'no'}`")
        for k, v in costs.items():
            if k not in ("economic_model", "uses_cloud", "vector_servers", "local_execution"):
                lines.append(f"- **{k.replace('_', ' ')}**: {v}")
    else:
        lines.append("_sin datos_")
    lines.append("")

    android = results.get("android_portability", {})
    lines.append("## Portabilidad futura a Android (investigación documental)\n")
    if android:
        for mod, notes in android.items():
            lines.append(f"### {mod}\n")
            notes = notes if isinstance(notes, dict) else {"ruta": notes}
            for k, v in notes.items():
                lines.append(f"- **{k.replace('_', ' ')}**: {v}")
            lines.append("")
    else:
        lines.append("_sin datos_")
    lines.append("")

    lines.append("---")
    lines.append("## Criterios de decisión (sin decisión final)\n")
    lines.append("Este informe entrega evidencia para ETAPA 1 (ComputeRuntimeAdapter real).")
    lines.append("La decisión de detección/embedding/búsqueda se tomará fuera de este benchmark.")
    lines.append("")

    return "\n".join(lines)


def write_report(results: dict, path: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(build_report(results))
    return path
