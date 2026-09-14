## Decisions

- **D1 — Decoder ubicación**: nueva unidad pura y aislada `app/engines/detection/onnx/decoder.py` (módulo dedicado dentro de la familia de detección ONNX). NO toca `CompositionRoot`, `Pipeline`, `Controller`, `UseCase` ni lógica de negocio. Función única `decode_yolox_output` + helpers internos.
- **D2 — Semántica real verificada (no supuesta)**: validado contra `benchmarks/models/yolox_nano.onnx` (provenance: export oficial Megvii YOLOX 0.1.1rc0, Apache-2.0) y contra el demo oficial `demo/ONNXRuntime/onnx_inference.py` de YOLOX:
  - Tensor `output [1, 3549, 85]`, float32. 3549 = 2704 + 676 + 169 (grids 52/26/13, strides 8/16/32 sobre 416).
  - Canales 0–3: coords sin activar — offset de centro en celdas (`cx`, `cy`) y `log(w)`, `log(h)` (rango empírico ≈[-2.6, 3.7]).
  - Canal 4: objectness ALREADY sigmoide (en [0,1], confirmado empíricamente).
  - Canales 5–85: class scores ALREADY sigmoide (en [0,1], confirmado empíricamente). 80 clases → COCO.
  - Rows indexadas stride-mayor (32 → 16 → 8) según export oficial; se itera por fila sin presumir orden más allá de strides conocidos.
- **D3 — Confianza**: `confidence = objectness * class_score` (ambas en [0,1]); idéntico al demo oficial. Threshold único desde `VISION_COMPUTE_CONFIDENCE_THRESHOLD` (0.5); sin hardcodear.
- **D4 — NMS class-aware**: supresión solo entre detecciones de la misma clase, IoU threshold desde `VISION_COMPUTE_NMS_THRESHOLD` (0.4). Puro numpy, determinista, sin torch ni scipy. Documentado en propuesta; evita eliminar objetos distintos de clases solapadas.
- **D5 — Coordenadas**: decode a espacio del modelo (`(cx+grid)*stride`, `exp(w/h)*stride` para 416²) → convertidas a x1y1x2y2 → al frame original vía geometría letterbox compartida (helper `letterbox_geometry` reutilizado por `preprocess_frame` y por el decoder: mismo `scale` y offsets ⇒ consistencia). Clip a límites del frame, ordenar esquinas, descartar NaN/Inf.
- **D6 — Contrato inmutable**: `DetectedObject.bounding_box` = `[x, y, width, height]` (top-left + tamaño) según `app/engines/shared/dto.py`; el decoder emite xywh a través de un `DetectedObjectFactory`/mapping directo. No se altera `IDetectionEngine`, `DetectionInput`, `DetectionOutput`, `DetectedObject`, `ComputeRuntimePort`, `DetectionStep`, `PipelineContext`, `EngineRegistry`.
- **D7 — Clases neutrales**: 80 labels de nombres COCO como `class_name`; `class_id` 1:1; NUNCA mapeo a referencias comerciales (la diferenciación de producto/embeddings es futuro, DINOv2).
- **D8 — Config**: sin variables nuevas; `ComputeSettings` ya expone `confidence_threshold` y `nms_threshold`. El decoder recibe valores por parámetro.
- **D9 — Wiring engine**: `detect()` llama al decoder tras inferencia, `metadata["decode"]="decoded"`, `model_version` del modelo, `get_supported_classes()` retorna los 80 labels; errores de formato raw → `DetectionProcessingException` existente (no se crean excepciones duplicadas).
- **D10 — Sin impacto de benchmark**: `benchmarks/` no se toca (inferencia oficial e historial de métricas intactos); decoder es numpy-only, sin dependencias nuevas; `HeadlessDetectionEngine` y fallback intactos.

## Consequences

- Ganancia: `/analyze` devuelve detecciones reales y verificables; contrato de entrada/salida estable; decoder testeable en aislamiento sin ORT.
- Costo: precisión NO validada (sin dataset real); un test de integración de modelo real cubre validez estructural, no métricas.
- Riesgo mitigado: el formato de salida fue validado empíricamente antes de implementar (requisito explícito del usuario); los tests de decoder son deterministas con tensores sintéticos.
- Trade-off: NMS class-aware con numpy puro puede no ser el más rápido; priorizamos corrección y ausencia de dependencias (no es ruta de baja latencia aún).

## Verification

- Unit: 212+ tests verdes (`pytest -m "unit or integration"`, venv prod). Test del ports-problem sigue en subproceso aislado.
- Integración: modelo real → inferencia real → decode → validez estructural (boxes finitos, en-frame, classes válidas). Imagen sintética puede dar 0 detecciones legítimas.
- Specs/validation final: `openspec validate --changes --strict`, `git diff` review, sin commit/push/branch.