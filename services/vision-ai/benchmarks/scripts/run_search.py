"""Simulacion de busqueda vectorial en proceso/CPU (tasks 6.1/6.2/6.3).

Genera un catalogo simulado de >=5000 embeddings de referencia (con ruido
controlado para alcanzar el volumen) y mide consultas 1xN y 5xN (producto
punto y coseno, top-k) sobre la baseline exacta NumPy. Escenario opcional de
25.000 vectores tras feature flag, con indice ligero opcional (FAISS/hnswlib)
solo si esta disponible.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402

from benchlib.metrics import peak_ram_and_cpu  # noqa: E402
from benchlib.protocol import measure_times  # noqa: E402
from benchlib.runner import (  # noqa: E402
    add_observation,
    add_run,
    load_results,
    save,
)

MIN_REFS = 5000
DIM = 512  # como CLIP ViT-B/32; coincide si los embedders estan presentes
FEATURE_FLAG_25K = "--25k"


def build_catalog(n_refs: int, dim: int, seed: int = 1234) -> np.ndarray:
    rng = np.random.default_rng(seed)
    base = rng.normal(size=(dim,)).astype(np.float32)
    catalog = rng.normal(loc=base, scale=1.0, size=(n_refs, dim)).astype(np.float32)
    norm = np.linalg.norm(catalog, axis=1, keepdims=True)
    return catalog / np.maximum(norm, 1e-8)


def run_scenario(results: dict, name: str, catalog: np.ndarray, queries: int, top_k: int, sim: str) -> None:
    dim = catalog.shape[1]
    q = build_catalog(queries, dim, seed=99)[:queries]

    def score():
        if sim == "cosine":
            c = catalog / np.maximum(np.linalg.norm(catalog, axis=1, keepdims=True), 1e-8)
            qn = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-8)
            return c @ qn.T
        return catalog @ q.T

    # top-k por consulta
    def search():
        s = score()
        idx = np.argsort(-s, axis=0)[:top_k]
        return idx

    timed_metrics = measure_times(search, warmup=1, repetitions=10)
    ram = peak_ram_and_cpu(search)
    timed_metrics.update(ram)

    run = {
        "candidate": name,
        "references": int(catalog.shape[0]),
        "queries": queries,
        "top_k": top_k,
        "similarity": sim,
        "dim": dim,
        "execution_provider": "CPU (NumPy)",
        "metrics": timed_metrics,
        "observaciones": "baseline exacta NumPy en proceso, sin servidor vectorial",
    }
    add_run(results, "vector_search", run)
    save(results)
    print(f"   {name}: refs={catalog.shape[0]} q={queries} topk={top_k} sim={sim} "
          f"time={timed_metrics['mean_ms']}ms ram={timed_metrics['peak_ram_mb']}MB")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--refs", type=int, default=MIN_REFS)
    parser.add_argument("--topk", type=int, default=5)
    parser.add_argument("--25k", action="store_true")
    args = parser.parse_args()

    results = load_results()
    dim = DIM

    n_refs = args.refs
    catalog = build_catalog(n_refs, dim)

    # Escenario 5000x1 y 5000x5: producto punto y coseno.
    for sim in ("dot", "cosine"):
        run_scenario(results, f"catalogo-{n_refs}x1-{sim}", catalog, 1, args.topk, sim)
        run_scenario(results, f"catalogo-{n_refs}x5-{sim}", catalog, 5, args.topk, sim)

    # Escenario opcional 25.000 vectores tras feature flag.
    if args.__dict__.get("25k") or FEATURE_FLAG_25K in sys.argv:
        catalog25 = build_catalog(25000, dim)
        add_observation(results, "Escenario opcional habilitado: catalogo de 25.000 vectores.")
        for sim in ("dot", "cosine"):
            run_scenario(results, f"catalogo-25000x1-{sim}", catalog25, 1, args.topk, sim)
    else:
        add_observation(results, "Escenario opcional de 25.000 vectores NO ejecutado (fuera del minimo exigido).")

    save(results)
    print("Busqueda vectorial completada.")


if __name__ == "__main__":
    main()
