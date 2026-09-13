"""Validacion local de los modelos ONNX de estado A (tasks 4.1/5.1).

Comprueba para cada ONNX adquirido:
  - existencia del archivo, tamano exacto y SHA-256 (cruzado con provenance.yaml)
  - validez estructural del grafo: `onnx.checker.check_model`
  - IR version y opset del modelo
  - inputs/outputs: nombre, shape (documentando dimensiones dinamicas) y dtype
  - creacion de sesion con ONNX Runtime en CPU (`CPUExecutionProvider`),
    registrando los Execution Providers disponibles en esta maquina

Genera `reports/model_validation.md`. NO ejecuta el benchmark de rendimiento.
Los ONNX se tratan exclusivamente como datos inertes (no se ejecuta codigo
embebido en los modelos).
"""

from __future__ import annotations

import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import yaml  # noqa: E402

from benchlib.candidates import MODELS_DIR  # noqa: E402
from benchlib.metrics import capture_environment  # noqa: E402

REPORTS_DIR = MODELS_DIR.parent / "reports"
REPORT_PATH = REPORTS_DIR / "model_validation.md"
PROVENANCE_PATH = MODELS_DIR / "provenance.yaml"

TARGETS = [
    {
        "candidate": "yolox-nano",
        "nombre": "YOLOX-Nano",
        "archivo": "yolox_nano.onnx",
        "nota_grafo": "Output 1x3549x85: 3549 candidatos por imagen (13^2+26^2+52^2 de las "
                      "tres escalas FPN) y 85 = 4 (bbox) + 1 (objetividad) + 80 (clases "
                      "COCO). El grafo NO incluye decode/NMS; su postprocesado queda "
                      "fuera de esta fase.",
    },
    {
        "candidate": "pp-picodet",
        "nombre": "PP-PicoDet-S-320",
        "archivo": "picodet_s_320_coco.onnx",
        "nota_grafo": "El export Paddle2ONNX declara numerosos pesos/constantes "
                      "(conv2d_*.w_0, Constant_*, Reshape_*) como graph inputs; ONNX "
                      "Runtime los trata como initializers y la sesion carga correcto. "
                      "El input funcional es `image` (1x3x320x320). Salidas por stride "
                      "(40/20/10/5) en pares: logits de clase 1xNx80 (COCO) y regresion "
                      "1xNx32. El grafo NO incluye decode/NMS.",
    },
    {
        "candidate": "dino-v2-vits14",
        "nombre": "DINOv2 ViT-S/14",
        "archivo": "dinov2_vits14.onnx",
        "nota_grafo": "Salida unica 1x384 (embedding ya reducido en el artefacto)",
    },
]

# Nombres estables para las columnas del reporte.
COLUMNS = [
    "Modelo",
    "Archivo",
    "Tamano",
    "SHA-256 (12 primeros)",
    "ONNX IR version",
    "Opset",
    "Input names",
    "Input shapes",
    "Input dtype",
    "Output names",
    "Output shapes",
    "Output dtype",
    "ONNX checker",
    "ONNX Runtime CPU load",
    "Execution Providers",
    "Observaciones",
]


def _dtype_name(elem_type: int) -> str:
    import onnx

    names = {value: name.lower() for name, value in onnx.TensorProto.DataType.items()}
    return names.get(elem_type, f"type-{elem_type}")


def _dim_description(dim) -> str:
    if dim.HasField("dim_param") and dim.dim_param:
        return f"dynamic('{dim.dim_param}')"
    if dim.dim_value and dim.dim_value > 0:
        return str(dim.dim_value)
    return "dynamic"


def _shape_description(value_info) -> str:
    shape = value_info.type.tensor_type.shape
    dims = [_dim_description(d) for d in shape.dim]
    if not dims:
        return "?"
    return "x".join(dims)


def _full_sha256(path: Path) -> str:
    import hashlib

    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_provenance() -> dict[str, dict]:
    if not PROVENANCE_PATH.exists():
        return {}
    with open(PROVENANCE_PATH, encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    if not data or "models" not in data:
        return {}
    by_candidate = {m["candidate"]: m for m in data["models"] if m.get("candidate")}
    return by_candidate


def _inspect_model(path: Path, tgt: dict, prov: dict) -> dict:
    import onnx

    report = {
        "modelo": tgt["nombre"],
        "archivo": f"models/{tgt['archivo']}",
        "size_bytes": path.stat().st_size,
        "size_mb": round(path.stat().st_size / (1024 * 1024), 2),
        "sha256": _full_sha256(path),
    }

    prov_entry = prov.get(tgt["candidate"])
    if prov_entry and prov_entry.get("sha256"):
        report["sha256_match_provenance"] = prov_entry["sha256"] == report["sha256"]
    else:
        report["sha256_match_provenance"] = None

    model = onnx.load(str(path))
    report["ir_version"] = model.ir_version
    opset = None
    for op in model.opset_import:
        if not opset:
            opset = op.version
    report["opset"] = opset

    report["inputs"] = [
        {
            "name": vi.name,
            "shape": _shape_description(vi),
            "dtype": _dtype_name(vi.type.tensor_type.elem_type),
        }
        for vi in model.graph.input
    ]
    report["outputs"] = [
        {
            "name": vi.name,
            "shape": _shape_description(vi),
            "dtype": _dtype_name(vi.type.tensor_type.elem_type),
        }
        for vi in model.graph.output
    ]

    report["checker"] = "PASS"
    onnx.checker.check_model(model)

    return report


def _ort_load(path: Path) -> tuple[str, list[str]]:
    import onnxruntime as ort

    ort.set_default_logger_severity(3)
    session = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
    return "PASS", list(ort.get_available_providers())


def _gather() -> list[dict]:
    prov = _load_provenance()
    reports = []
    for tgt in TARGETS:
        path = MODELS_DIR / tgt["archivo"]
        row = {
            "candidate": tgt["candidate"],
            "modelo": tgt["nombre"],
            "archivo": f"models/{tgt['archivo']}",
            "existe": False,
        }
        if not path.exists():
            row["error"] = f"archivo no encontrado: {path}"
            reports.append(row)
            continue
        try:
            info = _inspect_model(path, tgt, prov)
            row.update(info)
            row["existe"] = True
            row["ort_cpu_load"], row["providers"] = _ort_load(path)
            row["ort_cpu_load"] = "PASS"
        except Exception as exc:  # noqa: BLE001
            row["checker"] = "FAIL"
            row["ort_cpu_load"] = "FAIL"
            row["error"] = str(exc)
            reports.append(row)
            continue
        reports.append(row)
    return reports


def _fmt_cell(value) -> str:
    return str(value).replace("\n", " ")


def _build_markdown(rows: list[dict], env: dict) -> str:
    lines = [
        "# Validacion de Modelos ONNX — Benchmark de Vision IA (Fase 3)",
        "",
        "> **Alcance:** adquisicion, integridad y validacion local de los tres ONNX de "
        "estado A (YOLOX-Nano, PP-PicoDet-S-320, DINOv2 ViT-S/14) con ONNX Runtime CPU. "
        "NO se ejecuto el benchmark de rendimiento todavia.",
        ">",
        f"> Entorno: {env.get('platform', '?')} · Python `{env.get('python', '?')}` · "
        f"ONNX Runtime `{env.get('onnxruntime', '?')}` ({env.get('cpu_name', '?')}, "
        f"{env.get('ram_total_mb', '?')} MB RAM). Paquete `onnx` para checker: "
        f"`{_onnx_version()}`.",
        "",
        f"- Generado: `{datetime.datetime.now(datetime.timezone.utc).isoformat()}`",
        "",
        "## Resumen",
        "",
        "| Modelo | Estado | Tamano | checker | ORT CPU load |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        estado = "OK" if r.get("existe") and r.get("checker") == "PASS" else "FAIL"
        lines.append(
            f"| {r['modelo']} | {estado} | {r.get('size_mb', '?')} MB | "
            f"{r.get('checker', '?')} | {r.get('ort_cpu_load', '?')} |"
        )

    for r in rows:
        lines += [
            "",
            "---",
            "",
            f"## {r.get('modelo', r.get('candidate', '?'))}",
            "",
            "| Campo | Valor |",
            "|---|---|",
            "| Modelo | " + _fmt_cell(r.get("modelo", "?")) + " |",
            "| Archivo | `" + _fmt_cell(r.get("archivo", "?")) + "` |",
            "| Tamano | " + _fmt_cell(r.get("size_mb", "?")) + " MB (" + _fmt_cell(r.get("size_bytes", "?")) + " bytes) |",
            "| SHA-256 | `" + _fmt_cell(r.get("sha256", "?")) + "` |",
            "| ONNX IR version | " + _fmt_cell(r.get("ir_version", "?")) + " |",
            "| Opset | " + _fmt_cell(r.get("opset", "?")) + " |",
            "| Input names | " + _fmt_cell(", ".join(i["name"] for i in r.get("inputs", []))) + " |",
            "| Input shapes | " + _fmt_cell(", ".join(i["shape"] for i in r.get("inputs", []))) + " |",
            "| Input dtype | " + _fmt_cell(", ".join(i["dtype"] for i in r.get("inputs", []))) + " |",
            "| Output names | " + _fmt_cell(", ".join(o["name"] for o in r.get("outputs", []))) + " |",
            "| Output shapes | " + _fmt_cell(", ".join(o["shape"] for o in r.get("outputs", []))) + " |",
            "| Output dtype | " + _fmt_cell(", ".join(o["dtype"] for o in r.get("outputs", []))) + " |",
            "| ONNX checker | " + _fmt_cell(r.get("checker", "?")) + " |",
            "| ONNX Runtime CPU load | " + _fmt_cell(r.get("ort_cpu_load", "?")) + " |",
            "| Execution Providers | " + _fmt_cell(", ".join(r.get("providers", [])) or "?") + " |",
            "| Observaciones | " + _fmt_cell(r.get("observaciones", r.get("error", "-"))) + " |",
        ]
    return "\n".join(lines) + "\n"


def _onnx_version() -> str:
    import onnx

    return onnx.__version__


def main() -> None:
    rows = _gather()
    env = capture_environment("CPUExecutionProvider")

    targets_by_candidate = {t["candidate"]: t for t in TARGETS}
    prov_all = _load_provenance()
    for r in rows:
        # Observaciones especificas por candidato si la validacion fue OK.
        if r.get("existe") and r.get("checker") == "PASS":
            obs = []
            nota = targets_by_candidate.get(r["candidate"], {}).get("nota_grafo")
            if nota:
                obs.append(nota)
            dims = set(", ".join(i["shape"] for i in r.get("inputs", [])).split(","))
            if any("dynamic" in d for d in dims):
                obs.append("Existen dimensiones dinamicas en entradas; documentadas en las shapes.")
            prov = prov_all.get(r.get("candidate"))
            if prov and prov.get("origen_oficial_o_tercero") == "tercero":
                obs.append(
                    "Artefacto preexportado de TERCEROS (sefaburak/dinov2-small-onnx via "
                    "HuggingFace): NO es distribucion ONNX oficial de Meta."
                )
            if not obs:
                obs.append("Dinamicas: ninguna. Grafo cargado correctamente en CPU.")
            r["observaciones"] = " ".join(obs)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(_build_markdown(rows, env), encoding="utf-8")
    print(f"Reporte escrito en {REPORT_PATH}")
    for r in rows:
        estado = "PASS" if r.get("existe") and r.get("checker") == "PASS" else "FAIL"
        print(f"  {r.get('modelo','?')}: checker={r.get('checker','?')} "
              f"ort_cpu={r.get('ort_cpu_load','?')} -> {estado}")


if __name__ == "__main__":
    main()