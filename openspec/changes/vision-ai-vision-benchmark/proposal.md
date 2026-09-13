## Why

Angel Vision necesita identificar objetos físicos (PACA / UNIDAD) y reconocer SKUs mediante retrieval visual, pero hoy no existen modelos ML instalados ni evidencia empírica sobre qué tecnologías de detección, embedding y búsqueda vectorial son adecuadas para este producto en su hardware real. Antes de integrar cualquier motor de IA en `services/vision-ai` (ETAPA 1+), se requiere un **benchmark tecnológico controlado (ETAPA 0)** que permita comparar objetivamente candidatos por latencia, memoria, tamaño y compatibilidad — sin tomar todavía ninguna decisión definitiva ni tocar código productivo.

## What Changes

- Crear un **harness de benchmark aislado** bajo `services/vision-ai/benchmarks/` que ejecuta y mide candidatos de detección, embedding y búsqueda vectorial sobre un conjunto mínimo de imágenes públicas/sintéticas.
- Medir **detectores** (YOLOX-nano, RTMDet-Tiny, PP-PicoDet como mínimos; YOLOv8n/YOLO11n únicamente como referencia de comparación por su licencia AGPL) con métricas uniformes: tamaño, RAM, carga, inferencia, FPS, CPU, latencia p50/p95, aceleración disponible.
- Medir **embedders** (DINOv2 ViT-S/14 y CLIP ViT-B/32 como baseline; candidata adicional ligera si aplica): dimensiones, tiempo de inferencia, RAM, latencia p50/p95.
- Simular **vector search** con ≥5.000 referencias (consultas 1 y 5 embeddings; opcional 25.000 vectores), midiendo tiempo de búsqueda, RAM, top-k, producto punto/coseno y comportamiento en CPU.
- Evaluar **runtimes**: ONNX Runtime (obligatorio), OpenVINO Execution Provider (cuando sea viable), fallback CPU.
- Registrar **licencias e implicaciones comerciales** de cada candidato, con atención especial a Ultralytics/AGPL (solo referencia de benchmark, nunca dependencia de producción).
- Documentar la **portabilidad futura a Android** (ONNX → LiteRT/TFLite, cuantización INT8) como investigación, sin implementar nada de Android.
- Producir una **tabla comparativa objetiva** y un informe con criterios de decisión para las etapas posteriores.
- **No modificar** ningún componente productivo: `IDetectionEngine`, `HeadlessDetectionEngine`, pipeline `analyze`, `CompositionRoot`, `requirements.txt`, ni nada de Android.

## Capabilities

### New Capabilities

- `vision-benchmark`: Harness de benchmark tecnológico de visión IA — ejecución aislada de candidatos (detector, embedder, vector search), protocolo de métricas uniformes (latencia p50/p95, FPS, RAM, tamaño, aceleración), registro de licencias y generación de la tabla comparativa objetiva. Define qué debe hacer el benchmark y qué garantiza su salida; no define la arquitectura de producción.

### Modified Capabilities

_(ninguna — este cambio es 100% experimental/documental: no altera requisitos de capacidades existentes como `detection-engine`, `inference-engine`, `tracking-engine` o `counting-engine`)_

## Impact

- **Código**: solo archivos nuevos bajo `services/vision-ai/benchmarks/` (scripts de medición, fixtures mínimos, informes). Ninguna modificación a módulos productivos existentes.
- **Dependencias**: instaladas únicamente en un entorno aislado del benchmark (nunca en `requirements.txt` de producción); ONNX Runtime, runtimes de los candidatos y librería de índice vectorial ligera en proceso.
- **Hardware de medición**: Intel Core i5-1135G7 @ 2.40 GHz, 8 GB RAM, Intel Iris Xe integrada — exclusivamente hardware de desarrollo; no se asume como entorno de producción.
- **Decisiones**: este cambio NO selecciona ganador; produce evidencia para decidir en etapas posteriores. BENCHMARK ≠ PRODUCCIÓN.

---

# Detalle de la Propuesta

## Objetivo

Determinar empíricamente, antes de cualquier integración, qué tecnologías candidatas son adecuadas para Angel Vision midiendo runtime, latencia, memoria, tamaño y compatibilidad en el hardware disponible, dejando evidencia comparable y reproducible.

## Alcance

- Benchmark de detección física con categorías cerradas (PACA, UNIDAD).
- Benchmark de embedding visual sobre crops.
- Simulación de búsqueda vectorial contra catálogo (≥5.000 referencias) en CPU.
- Evaluación de runtimes de ejecución (ONNX Runtime / OpenVINO EP / CPU).
- Registro de licencias, costos y compatibilidad futura (Android, investigación).
- Informe comparativo final con tabla objetiva.

## Fuera de Alcance

- Decidir el detector/embedder definitivo (se decide después del benchmark).
- Implementar `ComputeRuntimeAdapter` real (ETAPA 1), catálogo visual real (ETAPA 2), pipeline end-to-end con modelos (ETAPA 3), piloto supervisado (ETAPA 4), Android offline real (ETAPA 5), embedding adaptado al dominio (ETAPA 6).
- Entrenar o fine-tunear modelos; medir precisión de producción de Angel Vision.
- Descargar datasets comerciales grandes o construir dataset de producción.
- Integrar APIs de visión pagas, servicios cloud o servidores vectoriales.
- Modificar código productivo, `requirements.txt`, Android, o instalar herramientas Android.

## Candidatos

| Rol | Candidato(s) | Notas |
|---|---|---|
| Detector | YOLOX-nano (Apache-2.0), RTMDet-Tiny (Apache-2.0), PP-PicoDet (Apache-2.0) | Mínimos obligatorios; pesos ligeros |
| Detector (referencia) | YOLOv8n / YOLO11n (Ultralytics, AGPL-3.0) | SOLO comparación técnica; prohibido como dependencia de producción |
| Embedder | DINOv2 ViT-S/14, CLIP ViT-B/32 (baseline) | Candidata adicional ligera documentable si es claramente más adecuada |
| Vector search | Índice en proceso (p. ej., similitud exacta con NumPy u opción ligera tipo FAISS/HNSW en CPU) | Sin servidores vectoriales; ≥5.000 referencias simuladas |
| Runtime | ONNX Runtime (obligatorio), OpenVINO EP (si viable), CPU (fallback) | Sin GPU dedicada |

El detector NO tendrá 5.000 clases de SKU: identifica categorías físicas cerradas; el SKU se resuelve por retrieval (crop → embedding → vector search → RecognitionCandidate → ConfidencePolicy).

## Hardware

- CPU: Intel Core i5-1135G7 @ 2.40 GHz · RAM: 8 GB · GPU: Intel Iris Xe integrada.
- Exclusivamente hardware de desarrollo; los resultados no se extrapilan a producción sin re-medición.

## Métricas

**Detector**: modelo, tamaño (MB), formato (ONNX/etc.), RAM utilizada, tiempo de carga, tiempo de inferencia, FPS aproximados, %CPU, aceleración disponible (OpenVINO EP sí/no), latencia p50, latencia p95.
**Embedder**: modelo, tamaño, dimensiones del embedding, tiempo de inferencia, RAM, latencia p50, latencia p95.
**Vector search**: escenarios 5.000×1 y 5.000×5 (opcional 25.000 vectores); tiempo de búsqueda, RAM, top-k, producto punto vs coseno, comportamiento en CPU.

## Metodología

1. Preparar conjunto mínimo controlado de datos (imágenes públicas pequeñas / sintéticas / de prueba); sin datasets comerciales grandes.
2. Exportar cada candidato a formato común (ONNX cuando sea posible) y registrar procedencia de pesos y licencia.
3. Ejecutar cada medición con el mismo protocolo: calentamiento, N repeticiones fijadas, misma resolución de entrada, misma máquina y condiciones.
4. Calcular p50/p95 por percentiles sobre las repeticiones; registrar RAM y CPU de forma uniforme.
5. Simular el catálogo vectorial generando/rellenando ≥5.000 embeddings de referencia y consultando con 1 y 5 embeddings por consulta.
6. Consolidar resultados en tabla única comparable + observaciones por candidato.

## Criterios de Aceptación

- El benchmark NO se considera exitoso por simplemente ejecutar un modelo: debe permitir comparar objetivamente Detector A vs B vs C y DINOv2 vs CLIP.
- Produce una tabla comparable con: modelo, tamaño, RAM, latencia p50, latencia p95, FPS, CPU, aceleración, licencia, compatibilidad futura Android, observaciones.
- Toda medición es reproducible (script + parámetros registrados).
- Queda explícito que **BENCHMARK ≠ PRODUCCIÓN**: la precisión real requerirá posteriormente un dataset interno de productos.
- No se toma decisión definitiva entre YOLOX/RTMDet/PicoDet ni entre DINOv2/CLIP dentro de este cambio.

## Licencias

Cada candidato registra: licencia, implicaciones para producto comercial, permiso de distribución, permiso de uso en producción. Atención especial a Ultralytics/**AGPL-3.0**: puede incluirse solo como referencia de benchmark y jamás como dependencia de producción. Se priorizan licencias permisivas (Apache-2.0/MIT).

## Costos

Solo tecnologías open source, gratuitas, de ejecución local. Se excluyen: APIs de visión pagas, servicios SaaS, servicios cloud obligatorios, servidores vectoriales dedicados.

## Riesgos

- Hardware modesto (8 GB RAM, iGPU) puede sesgar resultados o impedir ejecutar algún candidato → registrar limitaciones por candidato en lugar de descartarlo silenciosamente.
- Datos no representativos del dominio real → los resultados hablan de runtime/latencia/memoria, no de precisión de producción.
- Disponibilidad/exportación inconsistente de pesos a ONNX entre candidatos → documentar desvíos del protocolo.
- Riesgo legal si un peso AGPL termina filtrándose a producción → aislamiento estricto del entorno de benchmark y registro explícito de licencia en la tabla.
- OpenVINO EP puede no ser viable en esta configuración → queda documentado como "no viable", con fallback CPU siempre presente.

## Resultado Esperado

Un informe de benchmark (`services/vision-ai/benchmarks/`) con: metodología, entorno, datos usados, tabla comparativa objetiva de todos los candidatos, registro de licencias/costos, notas de portabilidad Android (investigación ONNX → LiteRT/TFLite, cuantización INT8, restricciones) y recomendaciones fundamentadas — sin decisión final — que sirvan de insumo directo para ETAPA 1 (ComputeRuntimeAdapter real).
