"""Adquisicion de pesos ONNX de los candidatos de estado A (tasks 4.1/5.1).

Fase 3: descarga/verifica SOLO los ONNX de estado A confirmados por la
auditoria documental (reports/model_availability.md):
    - YOLOX-Nano        (oficial, GitHub Release Megvii)
    - PP-PicoDet-S-320  (oficial, CDN de PaddleDetection deploy)
    - DINOv2 ViT-S/14   (artefacto preexportado de TERCEROS via HuggingFace)

- Registra procedencia/integridad reales en `models/provenance.yaml`
  (SHA-256, tamano, origen, licencia, fecha) calculados del archivo local.
- Verifica carga minima en ONNX Runtime (CPU). La validacion profunda del
  grafo la hace `scripts/validate_models.py` -> reports/model_validation.md.
- Los candidatos que requieren conversion (rtmdet-tiny, clip, mobilenet) o
  referencia AGPL diferida (yolov8n) quedan documentados como desviacion /
  pendiente, nunca descartados silenciosamente.
"""

from __future__ import annotations

import datetime
import hashlib
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import yaml  # noqa: E402

from benchlib.candidates import MODELS_DIR  # noqa: E402
from benchlib.runner import add_observation, load_results, save  # noqa: E402

AGQUIRE_DATE = datetime.date.today().isoformat()


def _targets() -> dict[str, dict]:
    return {
        "yolox-nano": {
            "nombre": "YOLOX-Nano",
            "role": "detector",
            "file": "yolox_nano.onnx",
            "url": "https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_nano.onnx",
            "proveedor": "Megvii-BaseDetection / YOLOX (GitHub Release 0.1.1rc0)",
            "origen_oficial_o_tercero": "oficial",
            "licencia": "Apache-2.0",
            "input_esperado": "1x3x416x416 float32 NCHW (per auditoria; el grafo hace fe en reports/model_validation.md)",
            "notas": "ONNX oficial preexportado del release 0.1.1rc0. No requiere conversion.",
        },
        "pp-picodet": {
            "nombre": "PP-PicoDet-S-320",
            "role": "detector",
            "file": "picodet_s_320_coco.onnx",
            "url": "https://paddledet.bj.bcebos.com/deploy/third_engine/picodet_s_320_coco.onnx",
            "proveedor": "PaddlePaddle / PaddleDetection (CDN oficial deploy/third_engine)",
            "origen_oficial_o_tercero": "oficial",
            "licencia": "Apache-2.0",
            "input_esperado": "1x3x320x320 float32 NCHW (per auditoria)",
            "notas": "ONNX oficial preexportado por PaddleDetection. URL antigua de candidates.py (paddlemodels...tar.gz) devolvia 404; sustituida por la confirmada.",
        },
        "dino-v2-vits14": {
            "nombre": "DINOv2 ViT-S/14",
            "role": "embedder",
            "file": "dinov2_vits14.onnx",
            "url": "https://huggingface.co/sefaburak/dinov2-small-onnx/resolve/main/dinov2_vits14.onnx",
            "proveedor": "HuggingFace repo `sefaburak/dinov2-small-onnx` (artefacto preexportado de terceros)",
            "origen_oficial_o_tercero": "tercero",
            "licencia": "Apache-2.0",
            "input_esperado": "1x3x224x224 float32 NCHW (per auditoria)",
            "notas": "Artefacto ONNX PREEXPORTADO DE TERCEROS, NO una distribucion ONNX oficial de Meta. El checkpoint original DINOv2 de Meta es Apache-2.0; el repo HF declara la misma licencia.",
        },
    }


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _user_agent() -> dict[str, str]:
    return {"User-Agent": "angel-vision-benchmark/0.1 (fase 3 adquisicion ONNX)"}


def url_alive(url: str) -> bool:
    """Verifica que la URL responde antes de descargar (peticion de rango)."""
    req = urllib.request.Request(url, method="GET", headers={**_user_agent(), "Range": "bytes=0-0"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return 200 <= r.status < 300
    except Exception as exc:  # noqa: BLE001
        print(f"  AVISO: URL no disponible ({url}): {exc}")
        return False


def download(url: str, dest: Path) -> bool:
    """Descarga `url` a `dest` si no existe. Retorna True si OK o ya existe."""
    if dest.exists():
        print(f"  ya existe: {dest.name} (no se vuelve a descargar)")
        return True
    print(f"  verificando URL: {url}")
    if not url_alive(url):
        print(f"  ERROR: la URL no responde; no se descarga {url}")
        return False
    print(f"  descargando {dest.name} ...")
    try:
        req = urllib.request.Request(url, headers=_user_agent())
        with urllib.request.urlopen(req, timeout=600) as r, open(dest, "wb") as out:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                out.write(chunk)
        print(f"  descargado: {dest.name} ({dest.stat().st_size} bytes)")
        return True
    except Exception as exc:  # noqa: BLE001
        print(f"  ERROR descargando {url}: {exc}")
        if dest.exists():
            dest.unlink()
        return False


def _validate_ort_load(file: Path, nombre: str) -> str:
    try:
        import onnxruntime as ort

        ort.set_default_logger_severity(3)
        _ = ort.InferenceSession(str(file), providers=["CPUExecutionProvider"])
        print(f"  OK: {nombre} carga en ONNX Runtime (CPU)")
        return "PASS"
    except Exception as exc:  # noqa: BLE001
        print(f"  AVISO: {nombre} no carga en ONNX Runtime: {exc}")
        return f"FAIL ({exc})"


def _drop_stale_observations(results: dict) -> None:
    """Elimina observaciones que esta fase deja desactualizadas/duplicadas."""
    stale = (
        "Desviacion de protocolo: yolox-nano no ofrece exportacion ONNX directa",
        "Desviacion de protocolo: dino-v2-vits14 no ofrece exportacion ONNX directa",
        "Desviacion de protocolo: pp-picodet no ofrece exportacion ONNX directa",
        "Detectores sin medicion ejecutada (pendientes de adquisicion de pesos ONNX)",
    )
    kept: list[str] = []
    for obs in results.get("observations", []):
        if any(marker in obs for marker in stale):
            continue
        if obs not in kept:
            kept.append(obs)
    results["observations"] = kept


def _add_phase_observations(results: dict) -> None:
    add_observation(
        results,
        "Fase 3 completada: modelos ONNX de estado A YOLOX-Nano, PP-PicoDet-S-320 y "
        "DINOv2 ViT-S/14 adquiridos, con integridad registrada en models/provenance.yaml "
        "y validacion del grafo en reports/model_validation.md.",
    )
    add_observation(
        results,
        "Detectores adquiridos pero SIN medicion ejecutada (task 4.2 pendiente): "
        "yolox-nano, pp-picodet. rtmdet-tiny pendiente de adquisicion: requiere "
        "conversion con PyTorch + MMDeploy (fuera del alcance de este venv).",
    )
    add_observation(
        results,
        "Referencia AGPL (YOLOv8n) NO descargada en esta fase: existe ONNX directo en "
        "ultralytics/assets, pero por alcance (solo estado A) y licencia la decision de "
        "adquirirla para 4.3 queda diferida.",
    )


def _write_provenance(records: list[dict]) -> None:
    docs = [
        "# Procedencia y adquisicion de pesos del benchmark (tasks 4.1/5.1).",
        "# Fase 3: ONNX de estado A adquiridos localmente. SHA-256 y tamanos calculados",
        "# del archivo local (no estimados). Los ONNX se tratan como datos inertes; el",
        "# codigo de los modelos no se ejecuta por separado.",
        "",
    ]
    models = []
    for r in records:
        models.append(
            {
                "nombre": r["nombre"],
                "candidate": r["candidate"],
                "role": r["role"],
                "archivo_local": f"models/{r['file']}",
                "url": r["url"],
                "proveedor": r["proveedor"],
                "origen_oficial_o_tercero": r["origen_oficial_o_tercero"],
                "licencia": r["licencia"],
                "sha256": r["sha256"],
                "tamano_bytes": r["tamano_bytes"],
                "tamano_mb": r["tamano_mb"],
                "fecha_adquisicion": r["fecha_adquisicion"],
                "input_esperado": r["input_esperado"],
                "notas_de_procedencia": r["notas"],
            }
        )
    body = yaml.safe_dump({"version": 2, "models": models}, sort_keys=False, allow_unicode=True)
    (MODELS_DIR / "provenance.yaml").write_text("\n".join(docs) + body, encoding="utf-8")


def main() -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    results = load_results()
    _drop_stale_observations(results)

    records: list[dict] = []
    ok = True
    for name, tgt in _targets().items():
        dest = MODELS_DIR / tgt["file"]
        if not download(tgt["url"], dest):
            ok = False
            continue
        record = {
            "candidate": name,
            "nombre": tgt["nombre"],
            "role": tgt["role"],
            "file": tgt["file"],
            "url": tgt["url"],
            "proveedor": tgt["proveedor"],
            "origen_oficial_o_tercero": tgt["origen_oficial_o_tercero"],
            "licencia": tgt["licencia"],
            "input_esperado": tgt["input_esperado"],
            "notas": tgt["notas"],
            "tamano_bytes": dest.stat().st_size,
            "tamano_mb": round(dest.stat().st_size / (1024 * 1024), 2),
            "sha256": sha256_file(dest),
            "fecha_adquisicion": AGQUIRE_DATE,
            "ort_cpu_load": _validate_ort_load(dest, tgt["nombre"]),
        }
        records.append(record)

    _write_provenance(records)
    if ok and records:
        _add_phase_observations(results)
    else:
        add_observation(results, "Fase 3: ALGUN modelo de estado A no pudo adquirirse; revisar logs.")
    save(results)
    print(f"\nProvenance escrito en {MODELS_DIR / 'provenance.yaml'}")
    print(f"Resultados actualizados en {MODELS_DIR.parent / 'reports' / 'results.json'}")


if __name__ == "__main__":
    main()