# Informe de Benchmark de Vision IA — ETAPA 0

> **ADVERTENCIA: BENCHMARK != PRODUCCIÓN.**
> Este informe compara candidatos en hardware de desarrollo (i5-1135G7, 8 GB RAM, Iris Xe).
> No representa precisión ni desempeño de producción y **no proclama ganador definitivo**.

- Generado: `2026-09-14T01:26:33.705865+00:00`
- Python: `3.14.5` · ONNX Runtime: `1.29.0`
- CPU: `Intel64 Family 6 Model 140 Stepping 1, GenuineIntel` · RAM total: `7991 MB`
- Plataforma: `Windows-11-10.0.26200-SP0`

## Metodología

- Calentamiento fijo: `3` repeticiones.
- N repeticiones: `30` por candidato.
- Resolución de entrada: `640x640`.
- Latencia p50/p95 por percentiles; RAM pico y CPU vía `psutil`.
- Reproducible: scripts + parámetros registrados en `results.json`.

## Detectores

| modelo | tamano_mb | ram_pico_mb | load_ms | p50_ms | p95_ms | fps | cpu_percent | ep | licencia | observaciones |
|---|---|---|---|---|---|---|---|---|---|---|
| yolox-nano | 3.49 | 87.86 | 111.04 | 53.86 | 152.80 | 15.65 | 363.41 | CPUExecutionProvider | Apache-2.0 | permitido |
| pp-picodet | 3.85 | 90.28 | 1105.96 | 62.72 | 76.25 | 15.34 | 361.21 | CPUExecutionProvider | Apache-2.0 | permitido |

## Embedders

| modelo | tamano_mb | dims | ram_pico_mb | p50_ms | p95_ms | fps | cpu_percent | ep | licencia | observaciones |
|---|---|---|---|---|---|---|---|---|---|---|
| dino-v2-vits14 | 82.63 | 384 | 170.67 | 288.29 | 469.18 | 3.28 | 377.82 | CPUExecutionProvider | Apache-2.0 | None |

## Vector Search (simulada, proceso/CPU)

| modelo | refs | queries | topk | sim | time_ms | ram_pico_mb | observaciones |
|---|---|---|---|---|---|---|---|
| catalogo-5000x1-dot | 5000 | 1 | 5 | dot | 2.02 | 46.15 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x1-dot | 5000 | 1 | 5 | dot | 1.07 | 46.31 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x1-dot | 5000 | 1 | 5 | dot | 2.26 | 46.17 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x1-dot | 5000 | 1 | 5 | dot | 2.64 | 45.90 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x5-dot | 5000 | 5 | 5 | dot | 7.71 | 52.07 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x5-dot | 5000 | 5 | 5 | dot | 4.11 | 52.13 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x5-dot | 5000 | 5 | 5 | dot | 6.04 | 51.73 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x5-dot | 5000 | 5 | 5 | dot | 10.12 | 51.82 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x1-cosine | 5000 | 1 | 5 | cosine | 31.72 | 61.85 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x1-cosine | 5000 | 1 | 5 | cosine | 16.99 | 61.93 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x1-cosine | 5000 | 1 | 5 | cosine | 94.26 | 61.52 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x1-cosine | 5000 | 1 | 5 | cosine | 45.74 | 61.60 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x5-cosine | 5000 | 5 | 5 | cosine | 74.19 | 61.95 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x5-cosine | 5000 | 5 | 5 | cosine | 20.68 | 61.93 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x5-cosine | 5000 | 5 | 5 | cosine | 74.73 | 61.73 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-5000x5-cosine | 5000 | 5 | 5 | cosine | 59.65 | 61.60 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-25000x1-dot | 25000 | 1 | 5 | dot | 9.65 | 100.56 | baseline exacta NumPy en proceso, sin servidor vectorial |
| catalogo-25000x1-cosine | 25000 | 1 | 5 | cosine | 177.03 | 149.40 | baseline exacta NumPy en proceso, sin servidor vectorial |

## Observaciones / Desviaciones de protocolo

- Desviacion de protocolo: rtmdet-tiny no ofrece exportacion ONNX directa descargable; origen https://download.openmmlab.com/mmdetection/v3.0/rtmdet/rtmdet_tiny_8xb32-300e_coco/rtmdet_tiny_8xb32-300e_coco_20220902_112414-78e30dcc.pth es rtmdet_tiny.onnx (.pth/.pt) y requiere conversion con torch (fuera de alcance del venv de benchmark). Medido en su runtime nativo u omitido segun viabilidad.
- Desviacion de protocolo: clip-vit-b32 no ofrece exportacion ONNX directa descargable; origen https://openaipublic.azureedge.net/clip/models/40d365715913c9da98579312b702a82c18be219cc2a73407c4526f58eba950af/ViT-B-32.pt es clip_vit_b32.onnx (.pth/.pt) y requiere conversion con torch (fuera de alcance del venv de benchmark). Medido en su runtime nativo u omitido segun viabilidad.
- Escenario opcional de 25.000 vectores NO ejecutado (fuera del minimo exigido).
- OpenVINO Execution Provider NO disponible en este entorno (providers disponibles: AzureExecutionProvider, CPUExecutionProvider). Se usa fallback CPU de ONNX Runtime garantizado; la no viabilidad queda documentada sin descartar ningun candidato.
- Fase 3 completada: modelos ONNX de estado A YOLOX-Nano, PP-PicoDet-S-320 y DINOv2 ViT-S/14 adquiridos, con integridad registrada en models/provenance.yaml y validacion del grafo en reports/model_validation.md.
- Detectores adquiridos pero SIN medicion ejecutada (task 4.2 pendiente): yolox-nano, pp-picodet. rtmdet-tiny pendiente de adquisicion: requiere conversion con PyTorch + MMDeploy (fuera del alcance de este venv).
- Referencia AGPL (YOLOv8n) NO descargada en esta fase: existe ONNX directo en ultralytics/assets, pero por alcance (solo estado A) y licencia la decision de adquirirla para 4.3 queda diferida.
- Detector rtmdet-tiny: modelo ONNX no presente en C:\Users\juana\Documents\angel-vision\services\vision-ai\benchmarks\models\rtmdet_tiny.onnx. Medicion omitida; pendiente de adquisicion de pesos.
- Detector pp-picodet: salidas ONNX sin decode/NMS (postprocesado no implementado en el harness); tiempo = inferencia RAW ONNX.
- Embedder clip-vit-b32: modelo ONNX no presente en C:\Users\juana\Documents\angel-vision\services\vision-ai\benchmarks\models\clip_vit_b32.onnx. Medicion omitida; pendiente de adquisicion de pesos.
- Embedder mobilenet-v3-large: modelo ONNX no presente en C:\Users\juana\Documents\angel-vision\services\vision-ai\benchmarks\models\mobilenet_v3_large.onnx. Medicion omitida; pendiente de adquisicion de pesos.
- Escenario opcional de 25.000 vectores NO ejecutado (fuera del minimo exigido).
- Escenario opcional habilitado: catalogo de 25.000 vectores.
- OpenVINO Execution Provider NO disponible en este entorno (providers disponibles: AzureExecutionProvider, CPUExecutionProvider). Se usa fallback CPU de ONNX Runtime garantizado; la no viabilidad queda documentada sin descartar ningun candidato.
- Detectores sin medicion ejecutada (pendientes de adquisicion de pesos ONNX): rtmdet-tiny. El harness esta listo para ejecutarlos al disponer de los modelos (scripts/run_detectors.py).
- Embedder clip-vit-b32: modelo ONNX no presente en C:\Users\juana\Documents\angel-vision\services\vision-ai\benchmarks\models\clip_vit_b32.onnx. Medicion omitida; pendiente de adquisicion de pesos.
- Embedder mobilenet-v3-large: modelo ONNX no presente en C:\Users\juana\Documents\angel-vision\services\vision-ai\benchmarks\models\mobilenet_v3_large.onnx. Medicion omitida; pendiente de adquisicion de pesos.
- OpenVINO Execution Provider NO disponible en este entorno (providers disponibles: AzureExecutionProvider, CPUExecutionProvider). Se usa fallback CPU de ONNX Runtime garantizado; la no viabilidad queda documentada sin descartar ningun candidato.
- Detectores sin medicion ejecutada (pendientes de adquisicion de pesos ONNX): rtmdet-tiny. El harness esta listo para ejecutarlos al disponer de los modelos (scripts/run_detectors.py).
- Detector rtmdet-tiny: modelo ONNX no presente en C:\Users\juana\Documents\angel-vision\services\vision-ai\benchmarks\models\rtmdet_tiny.onnx. Medicion omitida; pendiente de adquisicion de pesos.
- Detector pp-picodet: salidas ONNX sin decode/NMS (postprocesado no implementado en el harness); tiempo = inferencia RAW ONNX.
- OpenVINO Execution Provider NO disponible en este entorno (providers disponibles: AzureExecutionProvider, CPUExecutionProvider). Se usa fallback CPU de ONNX Runtime garantizado; la no viabilidad queda documentada sin descartar ningun candidato.
- Detectores sin medicion ejecutada (pendientes de adquisicion de pesos ONNX): rtmdet-tiny. El harness esta listo para ejecutarlos al disponer de los modelos (scripts/run_detectors.py).

## Licencias por candidato

### yolox-nano

- **license**: Apache-2.0
- **implicaciones comerciales**: permitido
- **permiso distribucion**: permitido (Apache-2.0)
- **permiso produccion**: permitido
- **android compat**: viable ONNX->TFLite/LiteRT, FP32; INT8 requiere calibracion
- **solo benchmark reference**: False

### rtmdet-tiny

- **license**: Apache-2.0
- **implicaciones comerciales**: permitido
- **permiso distribucion**: permitido (Apache-2.0)
- **permiso produccion**: permitido
- **android compat**: viable ONNX->TFLite/LiteRT; estructuras post-proceso a adaptar
- **solo benchmark reference**: False

### pp-picodet

- **license**: Apache-2.0
- **implicaciones comerciales**: permitido
- **permiso distribucion**: permitido (Apache-2.0)
- **permiso produccion**: permitido
- **android compat**: muy viable ONNX->TFLite/LiteRT; disenado para edge/ARM
- **solo benchmark reference**: False

### yolov8n-agpl-reference

- **license**: AGPL-3.0
- **implicaciones comerciales**: PROHIBIDO (AGPL-3.0)
- **permiso distribucion**: prohibido como dependencia de produccion; solo benchmark
- **permiso produccion**: PROHIBIDO (AGPL-3.0)
- **android compat**: viable tecnicamente ONNX->TFLite pero descartado por licencia
- **solo benchmark reference**: True

### dino-v2-vits14

- **license**: Apache-2.0
- **implicaciones comerciales**: permitido
- **permiso distribucion**: permitido (Apache-2.0)
- **permiso produccion**: permitido
- **android compat**: viable ONNX->TFLite/LiteRT, FP32; INT8 con calibracion
- **solo benchmark reference**: False

### clip-vit-b32

- **license**: MIT
- **implicaciones comerciales**: permitido
- **permiso distribucion**: permitido (MIT)
- **permiso produccion**: permitido
- **android compat**: viable ONNX->TFLite/LiteRT; careful con ops no soportadas
- **solo benchmark reference**: False

### mobilenet-v3-large

- **license**: Apache-2.0
- **implicaciones comerciales**: permitido
- **permiso distribucion**: permitido (Apache-2.0)
- **permiso produccion**: permitido
- **android compat**: excelente: disenado para movil/edge; ONNX->TFLite/LiteRT, INT8 muy viable
- **solo benchmark reference**: False

## Costos

- Modelo económico: `open-source`
- APIs comerciales/cloud: `no`
- Servidores vectoriales: `no`
- Ejecución local: `sí`
- **note**: Todo open source, gratuito y ejecucion local. Sin APIs comerciales, SaaS, cloud ni servidores vectoriales dedicados.

## Portabilidad futura a Android (investigación documental)

### yolox-nano

- **ruta conversion**: ONNX -> TFLite/LiteRT via onnx2tf o ai-edge-litert; entrada 1x3x640x640
- **tamano esperado mb**: ~3.8 (FP32); ~1.0-1.5 con INT8 (pesos)
- **cuantizacion int8**: viable con calibracion sobre conjunto de datos representativo; activaciones requieren calibracion robusta para evitar perdida
- **compatibilidad**: buena: backbone ligero, ops estandar (Conv/BN/ReLU, SiLU soportado en LiteRT moderno)
- **restricciones**: los modulos custom post-proceso (Decode) deben reimplementarse en el app Android o ejecutarse en NPU/CPU
- **licencia**: Apache-2.0

### rtmdet-tiny

- **ruta conversion**: ONNX -> TFLite/LiteRT via onnx2tf; entrada 1x3x640x640
- **tamano esperado mb**: ~4.9 (FP32); ~1.5-2.0 con INT8
- **cuantizacion int8**: viable; tener cuidado con dynamic shapes del decode y con Gather/Resize no totalmente soportados en algunas versiones LiteRT
- **compatibilidad**: aceptable; estructura RTMDet usa repetidos bloques estandar
- **restricciones**: decode de cajas requiere implementacion manual en Android; cuantizacion puede afectar mapas de atencion pequenos
- **licencia**: Apache-2.0

### pp-picodet

- **ruta conversion**: ONNX -> TFLite/LiteRT via Paddle2ONNX -> onnx2tf; ideal a 320x320 para movil
- **tamano esperado mb**: ~4.6 (FP32, 320); ~1.5 con INT8
- **cuantizacion int8**: muy viable; PP-PicoDet esta disenado para edge/ARM; referencias oficiales muestran INT8 a 320x320
- **compatibilidad**: excelente para Android/TFTLite; post-proceso NMS simple
- **restricciones**: requiere configurar el decoder NMS de Paddle en el lado Android
- **licencia**: Apache-2.0

### yolov8n-agpl-reference

- **ruta conversion**: ONNX -> TFLite/LiteRT tecnicamente viable, pero NO recomendado por licencia
- **tamano esperado mb**: ~6.2 (FP32); ~2.5 con INT8
- **cuantizacion int8**: viable tecnicamente
- **compatibilidad**: alta tecnicamente
- **restricciones**: AGPL-3.0: NO usar como dependencia de produccion ni en APK comercial. Solo referencia de benchmark.
- **licencia**: AGPL-3.0

### dino-v2-vits14

- **ruta conversion**: ONNX -> TFLite/LiteRT via onnx2tf; entrada 1x3x224x224
- **tamano esperado mb**: ~43 (FP32); ~11-14 con INT8 (pesos)
- **cuantizacion int8**: viable; vit small, activaciones trim en FP32 y pesos INT8 para ahorrar
- **compatibilidad**: aceptable; requiere capa de extraccion del CLS token o mean-pooling en lado Android
- **restricciones**: ViT puede tener ops (LayerNorm, MatMul) bien soportadas en LiteRT; el post-proceso de 'segment/CLS' debe hacerse fuera
- **licencia**: Apache-2.0

### clip-vit-b32

- **ruta conversion**: ONNX -> TFLite/LiteRT; entrada 1x3x224x224
- **tamano esperado mb**: ~151 (FP32); ~40-50 con INT8
- **cuantizacion int8**: viable pero pierde precision si activaciones no estan calibradas; usar FP16 en GPU o INT8 con calibracion cuidadosa
- **compatibilidad**: aceptable; red mas grande y mas pesada para 8 GB de RAM de desarrollo
- **restricciones**: es el candidato mas pesado; en Android puede requerir GPU/NPU o cuantizacion agresiva
- **licencia**: MIT

### mobilenet-v3-large

- **ruta conversion**: ONNX -> TFLite/LiteRT via onnx2tf; entrada 1x3x224x224; disenado para movil
- **tamano esperado mb**: ~18 (FP32); ~4-5 con INT8
- **cuantizacion int8**: muy viable y recomendada; backbone pensado para edge, minima perdida con calibracion
- **compatibilidad**: excelente para Android/TFLite; GLU/SE bloque estandar, ops soportadas
- **restricciones**: salida 1280-dim; para bajar a 512-dim requiere capa de pooling/reduccion en el app o usar 1280-dim
- **licencia**: Apache-2.0


---
## Criterios de decisión (sin decisión final)

Este informe entrega evidencia para ETAPA 1 (ComputeRuntimeAdapter real).
La decisión de detección/embedding/búsqueda se tomará fuera de este benchmark.
