# Design — vision-ai-vision-benchmark (ETAPA 0)

## Context

`services/vision-ai` está funcionalmente completo a nivel contractual: D1/D2 corregidos, CompositionRoot y DI de FastAPI operativos, pipeline `analyze`, HeadlessDetectionEngine con Recognition contractual, ConfidencePolicy (UNKNOWN/UNCONFIRMED), HeadlessTrackingEngine, Spatial Memory, conteo PACA/UNIDAD, offline queue y Training Evidence con autorización explícita; 167 tests en verde y working tree limpio. No existen modelos ML, YOLO, PyTorch ni OpenCV instalados, y no se ha descargado ningún modelo.

La arquitectura candidata post-benchmark es: detección física de categorías cerradas → crop → embedding visual → búsqueda contra catálogo → top-k → confidence → tracking → conteo. Este cambio NO integra nada: solo produce evidencia empírica para decidir. Ver proposal.md para motivación y specs/vision-benchmark/spec.md para el contrato.

Restricciones duras: hardware de desarrollo modesto (i5-1135G7, 8 GB RAM, Iris Xe integrada), ejecución local sin cloud ni APIs pagas, entorno Python actual `services/vision-ai/.venv`, y prohibición de tocar código productivo, `requirements.txt` o Android durante esta etapa.

## Goals / Non-Goals

**Goals:**

- Harness reproducible que mide detectores, embedders y búsqueda vectorial con un protocolo único (calentamiento + N repeticiones + percentiles p50/p95).
- Salida máquina-legible (`results.json`) más informe Markdown con la tabla comparativa obligatoria.
- Registro de licencias por candidato con evaluación comercial (distribución / producción), destacando AGPL como solo-referencia.
- Notas documentales de portabilidad Android (ONNX → LiteRT/TFLite, INT8).
- Aislamiento total del entorno de benchmark respecto al entorno productivo.

**Non-Goals:**

- Seleccionar ganador definitivo (YOLOX/RTMDet/PicoDet o DINOv2/CLIP).
- Medir precisión de producción ni entrenar/fine-tunear modelos.
- Implementar ETAPA 1–6 (ComputeRuntimeAdapter real, catálogo real, pipeline end-to-end, piloto, Android offline, embedding de dominio).
- Servidores vectoriales, SaaS o APIs de visión pagas.
- Modificar código productivo, `requirements.txt` o cualquier componente Android.

## Decisions

### D1. Ubicación física: `services/vision-ai/benchmarks/`
Todo vive en un paquete propio (`benchmarks/`) que no es importado por la aplicación ni importa módulos productivos. Los informes van a `benchmarks/reports/` y los artefactos pesados (pesos ONNX) a un directorio ignorado por git.
*Alternativa considerada*: carpeta fuera de `services/`. Se descarta porque mantiene el benchmark junto al servicio que eventualmente consumirá sus conclusiones, sin contaminar el paquete de aplicación.

### D2. Entorno aislado: venv dedicado + manifiesto propio
Se crea `benchmarks/requirements-benchmark.txt` (manifiesto explícito de lo instalado para el benchmark) y un virtualenv separado del `.venv` productivo. El `.venv` actual se usa solo para ejecuciones previas a instalar dependencias. Esto garantiza que PyTorch/OpenCV/runtimes nunca entren al entorno de producción y que AGPL quede confinado si se usa Ultralytics como referencia.
*Alternativa considerada*: instalar en `.venv` productivo. Descartada: contamina producción y complica auditar qué dependencia entró y por qué.

### D3. Formato común ONNX como denominador de comparación
Los candidatos de detección y embedding se exportan/consumen preferentemente en ONNX para que las diferencias medidas sean del modelo, no del framework. Cuando un candidato no ofrezca exportación razonable a ONNX, se documenta la desviación y se mide en su runtime nativo, marcado en observaciones.
*Alternativa considerada*: medir cada uno en su stack nativo. Descartada como base: introduce sesgo de framework imposible de atribuir.

### D4. Runtimes: ONNX Runtime obligatorio, OpenVINO EP condicional, CPU fallback
El runner intenta proveedores en orden: `OpenVINOExecutionProvider` (si el entorno/driver lo permite) → CPU. Cada corrida registra qué EP usó. La no viabilidad de OpenVINO en esta iGPU/driver es un resultado válido documentado, no un fallo del benchmark.
*Alternativa considerada*: exigir OpenVINO sí o sí. Descartada: depende de drivers del hardware de desarrollo y no debe bloquear la comparación.

### D5. Protocolo de medición uniforme
Para cada candidato y métrica temporal: calentamiento fijo, luego N repeticiones configurables (por defecto suficiente para percentiles estables en CPU), misma resolución de entrada, misma máquina y sin carga concurrente. RAM/CPU vía `psutil`; latencias p50/p95 por percentiles sobre repeticiones. Tamaños de archivo y RAM pico se registran crudos en `results.json`.
*Alternativa considerada*: promedios simples. Descartados: ocultan colas de latencia relevantes para video en tiempo real.

### D6. Vector search simulada en proceso
Catálogo sintético de ≥5.000 embeddings de referencia generados con los propios embedders candidatos (más ruido controlado si se necesita volumen). Consultas 1×N y 5×N embeddings; similitud exacta por producto punto y coseno sobre NumPy como baseline de verdad, con opción ligera de índice (p. ej., FAISS CPU u hnswlib) si está disponible en Windows sin fricción; escenario opcional de 25.000 vectores tras una feature flag.
*Alternativa considerada*: FAISS como obligatorio. Descartado: disponibilidad de builds en Windows puede variar; la referencia exacta en NumPy ya responde la pregunta de costo en este tamaño.

### D7. Datos mínimos controlados con manifiesto
Conjunto pequeño de imágenes públicas pequeñas/sintéticas bajo `benchmarks/data/` con `manifest` que registra origen y licencia de cada imagen. Objetivo exclusivo: ejercicio de runtime/latencia/memoria/tamaño, no representatividad estadística.
*Alternativa considerada*: dataset académico grande (COCO). Descartada: prohibido por alcance y no aporta a las métricas objetivo.

### D8. Salida dual: JSON + informe Markdown
Runner emite `results.json` (datos crudos por corrida) y el informe final se genera a partir de él: metodología, entorno, datos, tabla comparativa (modelo, tamaño, RAM, latencia p50/p95, FPS, CPU, aceleración, licencia, compatibilidad Android, observaciones), fichas de licencia/costos, notas Android y advertencia BENCHMARK ≠ PRODUCCIÓN.
*Alternativa considerada*: solo Markdown manual. Descartada: pierde trazabilidad y reproducibilidad.

## Risks / Trade-offs

- [Hardware de desarrollo limitado sesga resultados] → Registrar entorno exacto en cada informe; los resultados valen como comparativa relativa entre candidatos, no como proyección absoluta de producción.
- [Exportación ONNX inconsistente entre candidatos] → Documentar desviaciones del protocolo por candidato en observaciones; nunca silenciarlas.
- [Pesos AGPL (Ultralytics) pueden filtrarse a producción] → Confina todo en venv de benchmark + etiqueta visible "solo-benchmark" en resultados e informes + ficha de licencia con prohibición explícita.
- [FAISS/hnswlib pueden no instalarse limpio en Windows] → Baseline NumPy garantiza que el escenario mínimo siempre se ejecute; índices opcionales quedan marcados como opcionales.
- [Percentiles inestables con pocas repeticiones en CPU compartida] → Calentamiento fijo + N configurable + registro de condiciones; re-ejecución barata gracias a la salida JSON.
- [Tentación de "decidir ganador" durante el benchmark] → El spec lo prohíbe explícitamente; el informe entrega criterios de decisión, no decisión.

## Migration Plan

No aplica despliegue: este cambio no toca producción. Al completarse, el informe queda versionado bajo `services/vision-ai/benchmarks/reports/` como insumo de la ETAPA 1. Rollback = eliminar la carpeta `benchmarks/` (sin impacto en el resto del repo).

## Open Questions

- ¿Incluir una tercera candidata de embedding ligera (p. ej., variantes MobileNet/EfficientNet de retrieval) además de DINOv2 y CLIP? Deferrable: el spec exige "documentarla como candidata adicional" solo si existe alternativa claramente más adecuada; puede resolverse durante la investigación previa a la ejecución.
- ¿Ejecutar el escenario opcional de 25.000 vectores? Depende del tiempo disponible tras el mínimo exigido; no afecta contrato ni desglose de tareas.
