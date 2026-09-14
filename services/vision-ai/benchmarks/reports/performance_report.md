# Benchmark Results

> **IMPORTANTE: BENCHMARK != PRODUCCION.** Evidencia en hardware de desarrollo 
> (CPU), sin acelerador dedicado. No proclama ganador definitivo ni mide precision.



## Environment

| atributo | valor |
|---|---|
| Fecha generacion | `2026-09-14T01:26:33.705865+00:00` |
| Plataforma | `Windows-11-10.0.26200-SP0` |
| CPU | `Intel64 Family 6 Model 140 Stepping 1, GenuineIntel` |
| N cores | `8` |
| RAM total | `7991.3 MB` |
| Python | `3.14.5` |
| onnxruntime | `1.29.0` |
| Providers disponibles | `AzureExecutionProvider, CPUExecutionProvider` |
| Execution Provider usado | `CPUExecutionProvider` (fallback CPU, OpenVINO no disponible) |

Parametros de medicion: `warmup=10`, `repetitions=200` por candidato, batch=1, inputs sinteticos deterministas (semillas fijas). Latencias en ms, FPS = 1000/mean.

## YOLOX-Nano

| metrica | valor |
|---|---|
| Formato / tamano | ONNX, `3.49 MB` |
| Resolucion de entrada | `416x416` (shape `[[1, 3, 416, 416]]`) |
| Salida ONNX | shape `[[1, 3549, 85]]` |
| Load time | `111.0 ms` |
| Mean | `63.9 ms` (min `10.2`, max `523.6`) |
| p50 / p95 | `53.9` / `152.8 ms` |
| FPS (mean) | `15.6` |
| RAM pico | `87.9 MB` |
| CPU (%) | `363%` |

## PP-PicoDet-S-320

| metrica | valor |
|---|---|
| Formato / tamano | ONNX, `3.85 MB` |
| Resolucion de entrada | `320x320` (shape `[[1, 3, 320, 320]]`) |
| Salida ONNX | 8 outputs (P3-P6 cls `[1, 1600, 80]`...) |
| Load time | `1106.0 ms` |
| Mean | `65.2 ms` (min `47.7`, max `190.8`) |
| p50 / p95 | `62.7` / `76.3 ms` |
| FPS (mean) | `15.3` |
| RAM pico | `90.3 MB` |
| CPU (%) | `361%` |

> Nota: el artefacto ONNX exporta salidas RAW (sin decode/NMS). El tiempo registrado es **inferencia RAW ONNX**; un postprocesado (decode+NMS) en produccion anadira latencia no medida aqui. Ver observacion en results.json.

## DINOv2 ViT-S/14

| metrica | valor |
|---|---|
| Formato / tamano | ONNX, `82.63 MB` |
| Resolucion de entrada | `224x224` (shape `[[1, 3, 224, 224]]`) |
| Salida / dim embedding | `[1, 384]` / `384` (validado: `True`) |
| Load time | `606.3 ms` |
| Mean | `305.3 ms` (min `115.2`, max `730.3`) |
| p50 / p95 | `288.3` / `469.2 ms` |
| FPS (mean) | `3.28` |
| RAM pico | `170.7 MB` |
| CPU (%) | `378%` |

## Vector Search

Busqueda simula un catalogo de embeddings 512-dim (baseline exacta NumPy, en proceso, sin servidor vectorial). Escenarios 5.000 (minimo) y 25.000 (opcional).

| refs | queries | sim | top-k | mean (ms) | RAM pico (MB) |
|---|---|---|---|---|---|
| 5000 | 1 | cosine | 5 | 45.742 | 61.6 |
| 5000 | 1 | dot | 5 | 2.639 | 45.9 |
| 5000 | 5 | cosine | 5 | 59.650 | 61.6 |
| 5000 | 5 | dot | 5 | 10.117 | 51.8 |
| 25000 | 1 | cosine | 5 | 177.034 | 149.4 |
| 25000 | 1 | dot | 5 | 9.649 | 100.6 |

> Generacion de embeddings (DINOv2) y busqueda vectorial se miden por separado y NO se mezclan tiempos.

## Comparison

| modelo | tipo | tamano (MB) | resol. (px) | load (ms) | p50 (ms) | p95 (ms) | FPS | RAM (MB) | EP |
|---|---|---|---|---|---|---|---|---|---|
| yolox-nano | detector | 3.49 | 416 | 111.0 | 53.9 | 152.8 | 15.6 | 87.9 | CPUExecutionProvider |
| pp-picodet | detector (RAW) | 3.85 | 320 | 1106.0 | 62.7 | 76.3 | 15.3 | 90.3 | CPUExecutionProvider |
| dino-v2-vits14 | embedder | 82.63 | 224 | 606.3 | 288.3 | 469.2 | 3.3 | 170.7 | CPUExecutionProvider |

- YOLOX-Nano es el detector mas rapido en CPU (p50 53.9 ms vs 62.7 ms) a un tamano y RAM similares; PP-PicoDet ofrece la misma licencia (Apache-2.0) y mejor diseno edge pero requiere decode/NMS adicional no medido.
- DINOv2 ViT-S/14 es el unico embedder disponible: 384-dim validado, p50 ~288 ms, 82.63 MB, ~170 MB de RAM.
- Ningun modelo fallo; los candidatos sin pesos ONNX (rtmdet-tiny, CLIP ViT-B/32, MobileNetV3, YOLOv8n AGPL) quedaron documentados como pendientes (requieren conversion con PyTorch, fuera del alcance del venv).

## Limitations

- Hardware de desarrollo sin acelerador (OpenVINO no disponible); solo `CPUExecutionProvider` de ONNX Runtime 1.29.
- PP-PicoDet medido RAW (sin decode/NMS): latencia total en produccion sera mayor.
- Dataset sintetico (12 imagenes); sin curva de precision (no hay ground-truth de la tarea).
- Embedding y busqueda simulada (catalogos sinteticos, no embeddings reales de DINOv2).
- 200 repeticiones por candidato en CPU compartida pueden reflejar ruido de sistema; p50/p95 reportados con corridas identicas.

## Conclusion

Evidencia de rendimiento capturada para los 3 modelos ONNX de estado A con integridad validada (provenance + modelo). Resultados estructurados en `reports/results.json` y tabla consolidada en `reports/README.md`. No se declara modelo de produccion definitivo: la decision de deteccion/embedding/busqueda requiere ETAPA 1 (ComputeRuntimeAdapter real, IA en target Android) y tests de precision fuera del alcance de este benchmark.
