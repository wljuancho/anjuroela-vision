"""Esquema de salida `results.json` (task 3.3).

Estructura de datos crudos por corrida, por candidato, con metricas, EP y
condiciones. El generador de informe Markdown se alimenta de este esquema.
"""

from __future__ import annotations

import os

RESULT_SCHEMA = {
    "schema_version": 1,
    "benchmark": "vision-ai-benchmark-etapa-0",
    "generated_at": None,  # ISO timestamp al escribir
    "environment": {},     # ver benchlib.metrics.capture_environment
    "protocol": {
        "warmup": 3,
        "repetitions": 30,
        "input_resolution": "640x640",
    },
    "detectors": {},       # name -> lista de corridas (dict)
    "embedders": {},       # name -> lista de corridas (dict)
    "vector_search": {},   # name -> lista de corridas (dict)
    "licenses": {},        # name -> ficha de licencia (dict)
    "costs": {},           # evaluacion de costos
    "android_portability": {},  # name -> notas documentales
    "observations": [],    # lista de strings / desviaciones de protocolo
    "disclaimer": "BENCHMARK != PRODUCCION. Resultados sobre hardware de desarrollo.",
}

# Nombre canonico del campo de manifest en cada imagen.
DATASET_MANIFEST_FIELD = "manifest.yaml"


def default_schema() -> dict:
    import copy

    return copy.deepcopy(RESULT_SCHEMA)


def ensure_parent(path: str) -> None:
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)


def write_json(results: dict, path: str) -> str:
    import json

    ensure_parent(path)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(results, fh, ensure_ascii=False, indent=2)
    return path
