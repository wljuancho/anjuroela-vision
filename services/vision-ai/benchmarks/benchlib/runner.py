"""Orquestador del benchmark (resultados + informe final).

Centraliza el ciclo de vida de `results.json` y del informe Markdown para que
los scripts de deteccion/embedding/busqueda solo aporten corridas crudas.
"""

from __future__ import annotations

import datetime
import json
from pathlib import Path

from . import metrics
from .report import build_report
from .schema import RESULT_SCHEMA, write_json

BENCH_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = BENCH_ROOT / "reports"
RESULTS_PATH = REPORTS_DIR / "results.json"
REPORT_PATH = REPORTS_DIR / "README.md"


def load_results(path: Path | None = None) -> dict:
    path = path or RESULTS_PATH
    if path.exists():
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return new_results()


def new_results(execution_provider: str | None = None) -> dict:
    import copy

    results = copy.deepcopy(RESULT_SCHEMA)
    results["environment"] = metrics.capture_environment(execution_provider)
    results["generated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    # Ficha de costos por defecto: siempre open-source, local, sin cloud.
    results["costs"] = {
        "economic_model": "open-source",
        "uses_cloud": False,
        "vector_servers": False,
        "local_execution": True,
        "note": "Sin APIs comerciales, SaaS ni servidores vectoriales dedicados.",
    }
    return results


def add_run(results: dict, family: str, run: dict) -> None:
    """Anexa una corrida cruda a la familia correspondiente."""
    results.setdefault(family, {})
    name = run.get("candidate", "unknown")
    results[family].setdefault(name, []).append(run)


def add_license(results: dict, name: str, license_card: dict) -> None:
    results.setdefault("licenses", {})[name] = license_card


def add_observation(results: dict, observation: str) -> None:
    results.setdefault("observations", []).append(observation)


def save(results: dict, path: Path | None = None, report_path: Path | None = None) -> tuple[str, str]:
    path = path or RESULTS_PATH
    report_path = report_path or REPORT_PATH
    results["generated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    write_json(results, str(path))
    write_report_md(results, str(report_path))
    return str(path), str(report_path)


def write_report_md(results: dict, path: str) -> str:
    import os

    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(build_report(results))
    return path
