"""Paquete del harness de benchmark de vision IA de Angel Vision (ETAPA 0).

Benchmark aislado y reproducibles: nunca es importado por la aplicacion
productiva y nunca importa modulos productivos. Ver proposal/design en
openspec/changes/vision-ai-vision-benchmark.
"""

from .schema import DATASET_MANIFEST_FIELD, RESULT_SCHEMA, write_json  # noqa: F401
from .protocol import (  # noqa: F401
    DEFAULT_REPETITIONS,
    DEFAULT_WARMUP,
    measure_times,
    percentiles,
    timed,
)
from .metrics import capture_environment, peak_ram_and_cpu  # noqa: F401
from .report import build_report  # noqa: F401

__all__ = [
    "DATASET_MANIFEST_FIELD",
    "RESULT_SCHEMA",
    "DEFAULT_REPETITIONS",
    "DEFAULT_WARMUP",
    "measure_times",
    "percentiles",
    "capture_environment",
    "peak_ram_and_cpu",
    "build_report",
    "write_json",
]
