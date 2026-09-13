"""Captura de RAM pico, uso de CPU y entorno de la corrida (task 3.2).

Usa `psutil` para medir el proceso actual. El entorno registra CPU, RAM
total, runtime y Execution Provider usado por corrida.
"""

from __future__ import annotations

import os
import platform
import sys
from typing import Callable

try:
    import psutil
except ImportError:  # pragma: no cover
    psutil = None


def platform_cpu_name() -> str:
    """Devuelve un nombre de CPU legible y portable entre SO."""
    return str(platform.processor()) or str(platform.machine())


def _sample_ram_mb(proc) -> float:
    try:
        return proc.memory_info().rss / (1024 * 1024)
    except Exception:  # pragma: no cover
        return 0.0


def peak_ram_and_cpu(work: Callable[[], object]) -> dict[str, float]:
    """Ejecuta `work` muestreando RAM del proceso y CPU (si psutil existe).

    Retorna dict con:
    - peak_ram_mb:      maxima RSS observada durante la ejecucion
    - avg_ram_mb:       RSS media
    - cpu_percent:      uso medio aproximado de CPU del proceso
    """
    if psutil is None:
        work()
        return {"peak_ram_mb": 0.0, "avg_ram_mb": 0.0, "cpu_percent": 0.0}

    proc = psutil.Process(os.getpid())
    samples: list[float] = []
    cpu_samples: list[float] = []
    running = {"done": False}

    def sampler():
        while not running["done"]:
            samples.append(_sample_ram_mb(proc))
            try:
                cpu_samples.append(proc.cpu_percent(interval=None))
            except Exception:  # pragma: no cover
                pass
            import time as _t
            _t.sleep(0.005)

    import threading

    thread = threading.Thread(target=sampler, daemon=True)
    thread.start()
    try:
        work()
    finally:
        running["done"] = True
        thread.join(timeout=0.5)

    peak = max(samples) if samples else 0.0
    avg = sum(samples) / len(samples) if samples else 0.0
    cpu = sum(cpu_samples) / len(cpu_samples) if cpu_samples else 0.0
    return {
        "peak_ram_mb": round(peak, 2),
        "avg_ram_mb": round(avg, 2),
        "cpu_percent": round(cpu, 2),
    }


def capture_environment(execution_provider: str | None = None) -> dict:
    """Registra el entorno de la corrida de forma reproducible."""
    if psutil is not None:
        ram_total_mb = psutil.virtual_memory().total / (1024 * 1024)
        cpu_count = psutil.cpu_count()
    else:  # pragma: no cover
        ram_total_mb = 0.0
        cpu_count = 0
    return {
        "python": sys.version.split(" ")[0],
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu_name": platform_cpu_name(),
        "cpu_count": cpu_count,
        "ram_total_mb": round(ram_total_mb, 2),
        "execution_provider": execution_provider or "CPUExecutionProvider",
        "onnxruntime": _onnxruntime_version(),
    }


def _onnxruntime_version() -> str:
    try:
        import onnxruntime

        return onnxruntime.__version__
    except Exception:  # pragma: no cover
        return "n/a"
