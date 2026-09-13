"""Protocolo de medicion uniforme del benchmark (task 3.1).

- Calentamiento fijo antes de medir.
- N repeticiones configurables por scenari.
- Misma resolucion de entrada dentro de una corrida.
- Latencias p50/p95 calculadas por percentiles sobre las repeticiones.
- FPS aproximados, tiempo de carga e inferencia.
"""

from __future__ import annotations

import statistics
import time
from typing import Callable, Sequence

DEFAULT_WARMUP = 3
DEFAULT_REPETITIONS = 30


def percentiles(samples: Sequence[float], ps: Sequence[float]) -> dict[str, float]:
    """Calcula percentiles sobre una secuencia de latencias (ms).

    Retorna un dict con claves como 'p50', 'p95' con los valores expresados
    en milisegundos.
    """
    if not samples:
        return {f"p{int(p)}": 0.0 for p in ps}
    ordered = sorted(samples)
    n = len(ordered)
    out: dict[str, float] = {}
    for p in ps:
        if p <= 0:
            out[f"p{int(p)}"] = ordered[0]
        elif p >= 100:
            out[f"p{int(p)}"] = ordered[-1]
        else:
            idx = (n - 1) * (p / 100.0)
            lo = int(idx)
            hi = min(lo + 1, n - 1)
            frac = idx - lo
            out[f"p{int(p)}"] = ordered[lo] * (1.0 - frac) + ordered[hi] * frac
    return out


def measure_times(
    infer_fn: Callable[[], None],
    warmup: int = DEFAULT_WARMUP,
    repetitions: int = DEFAULT_REPETITIONS,
) -> dict[str, float]:
    """Mide el tiempo de inferencia de `infer_fn` con calentamiento.

    `infer_fn` debe ejecutar una inferencia completa (y retornar None; los
    resultados se toman por la propia funcion de cierre).

    Retorna un dict con:
    - warmup_runs: int
    - repetitions_run: int
    - load_ms: float        (tiempo de carga medido fuera; 0 por defecto aqui)
    - mean_ms, min_ms, max_ms
    - p50_ms, p95_ms (y cualquier percentil solicitado por `percentiles`)
    - fps: float            (1000 / mean_ms)
    """
    for _ in range(warmup):
        infer_fn()

    latencies_ms: list[float] = []
    for _ in range(repetitions):
        start = time.perf_counter()
        infer_fn()
        latencies_ms.append((time.perf_counter() - start) * 1000.0)

    mean_ms = statistics.mean(latencies_ms)
    perc = percentiles(latencies_ms, [50, 95])
    return {
        "warmup_runs": warmup,
        "repetitions_run": repetitions,
        "load_ms": 0.0,
        "mean_ms": round(mean_ms, 3),
        "min_ms": round(min(latencies_ms), 3),
        "max_ms": round(max(latencies_ms), 3),
        "p50_ms": round(perc["p50"], 3),
        "p95_ms": round(perc["p95"], 3),
        "fps": round(1000.0 / mean_ms, 3) if mean_ms > 0 else 0.0,
        "samples": [round(v, 3) for v in latencies_ms],
    }


def timed(fn: Callable[[], object]) -> tuple[object, float]:
    """Ejecuta `fn` y retorna (resultado, tiempo_ms)."""
    start = time.perf_counter()
    result = fn()
    return result, (time.perf_counter() - start) * 1000.0
