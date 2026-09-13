# Benchmark de Visión IA — ETAPA 0

Harness de benchmark tecnológico aislado y reproducible de Angel Vision.
Compara candidatos de **detección**, **embedding** y **búsqueda vectorial**
bajo un protocolo de métricas uniforme, registra **licencias** y genera una
**tabla comparativa objetiva** — sin tocar ningún componente productivo ni
decidir ganador definitivo.

> **ADVERTENCIA: BENCHMARK ≠ PRODUCCIÓN.** Los resultados valen como
> comparativa relativa en hardware de desarrollo (i5-1135G7, 8 GB RAM, Iris Xe),
> no como proyección absoluta ni precisión de producción.

## Aislamiento

- Todo vive bajo `services/vision-ai/benchmarks/`; la aplicación productiva no lo
  importa y el benchmark no importa módulos productivos.
- Dependencias confinadas al venv dedicado `.venv-benchmark` y al manifiesto
  `requirements-benchmark.txt`. **Nada entra a `requirements.txt` de producción.**
- Pesos/modelos e imágenes generadas quedan excluidos de git (`models/`,
  `data/images/`, `.venv-benchmark/`); scripts, manifiestos e informes se versionan.

## Estructura

```
benchmarks/
  benchlib/                  # núcleo del harness (paquete propio)
    protocol.py              #    medición uniforme (warmup, N reps, p50/p95, FPS)
    metrics.py               #    RAM pico + CPU vía psutil + entorno
    schema.py                #    esquema results.json
    report.py                #    generador de informe Markdown
    runner.py                #    orquestador resultados + informe
    candidates.py            #    registro de candidatos (origen/licencia)
    android_notes.py         #    notas documentales Android (ONNX -> LiteRT)
  data/
    images/                  # imágenes sintéticas generadas (ignoradas)
    manifest.yaml            # procedencia y licencia de cada imagen
  models/
    provenance.yaml          # procedencia/licencia de los pesos (pesos ignorados)
  reports/
    results.json             # datos crudos por corrida (reproducibilidad)
    README.md                # informe final
  scripts/
    generate_dataset.py      # 2.1/2.2 imágenes sintéticas + manifiesto
    fetch_models.py          # 4.1/5.1 adquisición de pesos ONNX + procedencia
    run_detectors.py         # 4.2/4.3/7.x medición de detectores
    run_embedders.py         # 5.2/7.x medición de embedders
    run_search.py            # 6.x simulación de búsqueda vectorial
    build_report.py          # 8.1/9.x/10.x licencias, costos, portabilidad, informe
```

## Protocolo de medición

- Calentamiento fijo, luego N repeticiones configurables (default 30).
- Misma resolución de entrada por corrida (640×640 detectores, 224×224 embedders).
- Latencias p50/p95 por percentiles; FPS = 1000/mean; RAM pico y CPU vía `psutil`.
- Entorno (CPU, RAM total, runtime, Execution Provider) registrado por corrida.
- Aislado por escenario, reproducible: parámetros + seed registrados.

## Reproducción

```powershell
# 1. Entorno dedicado (solo si no existe)
#    python -m venv .venv-benchmark
#    .venv-benchmark\Scripts\pip install -r requirements-benchmark.txt

# 2. Datos mínimos
.venv-benchmark\Scripts\python scripts\generate_dataset.py

# 3. Búsqueda vectorial (no requiere modelos)
.venv-benchmark\Scripts\python scripts\run_search.py
#    (opcional 25k: --25k)

# 4. Detectar/embed → requiere pesos ONNX en models/ (ver fetch_models.py)
.venv-benchmark\Scripts\python scripts\run_detectors.py
.venv-benchmark\Scripts\python scripts\run_embedders.py

# 5. Informe final (licencias, costos, portabilidad Android, tabla)
.venv-benchmark\Scripts\python scripts\build_report.py
```

El resultado queda en `reports/results.json` (datos crudos) y `reports/README.md`
(informe final). Re-ejecutar los scripts regenera ambos de forma reproducible.

## Runtimes

- **ONNX Runtime (CPU)** como runtime obligatorio.
- **OpenVINO EP**: se intenta si el provider está disponible; si no, se registra
  como no viable en observaciones y se usa fallback CPU sin descartar al candidato.
- En esta máquina, `onnxruntime` expone solo CPU (y Azure); OpenVINO queda
  documentado como no viable en este entorno.

## Licencias

Cada candidato registra licencia, implicaciones comerciales, permiso de
distribución y permiso de producción. Candidatos permisivos prioritarios
(Apache-2.0/MIT). **Ultralytics (YOLOv8/YOLO11) es AGPL-3.0: solo referencia de
benchmark, jamás dependencia de producción** (marcado "solo-benchmark").

## Cierre

- Ningún módulo productivo fue modificado (verificar con `git status`).
- Suite productiva en verde.
- Rollback = eliminar la carpeta `benchmarks/` (sin impacto en el resto del repo).
