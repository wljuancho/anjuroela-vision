# Auditoría de Disponibilidad de Modelos ONNX — Benchmark de Visión IA

> **Alcance:** AUDITORÍA documental de disponibilidad, origen, formato, licencia y viabilidad ONNX Runtime/Android de cada candidato. NO se descargaron ni instalaron modelos ni pesos; ninguna medición de inferencia se ejecutó con estos modelos (tasks 4.1/4.2/4.3/5.1/5.2/7.1 siguen pendientes hasta adquirir/fabricar los ONNX).
>
> **Método de verificación:** búsqueda documental (README oficiales, Guías de export y Releases) y comprobación de disponibilidad HTTP de las URLs citadas (estado 200/redirección válida corroborada por petición de rango). Fecha de auditoría: `2026-09-03`.

---

## Tabla comparativa de disponibilidad ONNX

| Candidato | Tipo | ONNX oficial descargable | Fuente | Conversión requerida | Licencia | Input | Embedding | ONNX Runtime CPU | Android futuro | Estado |
|---|---|---|---|---|---|---|---|---|---|---|
| YOLOX-Nano | Detector | **Sí (oficial)** | Release oficial Megvii YOLOX `0.1.1rc0` / `yolox_nano.onnx` | No | Apache-2.0 | 416×416 | — | Sí | Viable (ONNX→LiteRT; decode manual) | **A** |
| RTMDet-Tiny | Detector | No (solo weights `.pth`) | Checkpoint oficial MMDetection `rtmdet_tiny_8xb32-300e_coco` | Sí (PyTorch + MMDeploy → ONNX) | Apache-2.0 | 640×640 | — | Sí | Aceptable (post-proceso a adaptar) | **B** |
| PP-PicoDet-S-320 | Detector | **Sí (oficial)** | PaddleDetection deploy `picodet_s_320_coco.onnx` (y `..._coco_lcnet.onnx`) | No | Apache-2.0 | 320×320 | — | Sí | Muy viable (diseñado edge/ARM) | **A** |
| YOLOv8n (referencia AGPL) | Detector | No (solo `.pt`) | Ultralytics assets release `yolov8n.pt` | Sí (Ultralytics export `format=onnx`) | AGPL-3.0/Enterprise | 640×640 | — | Sí | Técnicamente sí; prohibido por licencia | **C** |
| DINOv2 ViT-S/14 | Embedder | **Sí (tercero confiable, HF)** | HF `sefaburak/dinov2-small-onnx` → `dinov2_vits14.onnx` (~86 MB, Apache-2.0) | No | Apache-2.0 | 224×224 | 384 | Sí | Viable (CLS token extracción fuera) | **A** |
| CLIP ViT-B/32 | Embedder | No en repo oficial; pre-exportados de terceros | Oficial OpenAI HF sin ONNX en `main`; pre-exportados 3rd-party (ej. `rachit9876/CLIP-ONNX`) | Sí (Optimum/torch.onnx del `.pt`) | MIT | 224×224 | 512 | Sí | Viable (encoder visual; pesado ~151 MB) | **B** |
| MobileNetV3-Large | Embedder | No (modelo torchvision) | TorchVision pretrained ImageNet → ONNX | Sí (simple, torchvision → onnx) | Apache-2.0 | 224×224 | 1280 | Sí | Excelente (diseñado móvil, INT8) | **B** |

**Clasificación de estado:**
- **A — Descargable sin fricción:** ya existe un artefacto ONNX directamente descargable, verificado por URL (YOLOX-Nano, PP-PicoDet, DINOv2 ViT-S/14).
- **B — Requiere conversión pero totalmente viable:** el ONNX se fabrica partiendo de un checkpoint/licencia limpia (Apache-2.0/MIT) sin barreras (RTMDet-Tiny, CLIP, MobileNetV3).
- **C — Descargable pero con restricción de licencia:** el ONNX existe/se fabrica, pero AGPL-3.0 prohíbe su uso en producción (YOLOv8n — solo benchmark).
- **D — No viable:** sin candidato en esta auditoría (OpenVINO EP ya documentado como no viable en este entorno; ningún modelo cae en D por disponibilidad).

---

## Detalle por candidato

### 1. YOLOX-Nano (detector) — Estado A
- **ONNX oficial descargable: SÍ.** El README oficial de Megvii indica el ONNX preexportado en el Release `0.1.1rc0`:
  `https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_nano.onnx` (verificado 200).
- **Input:** test size **416×416** (no 640). Params 0.91M, mAP 25.8.
- **Licencia:** Apache-2.0 → distribución y producción permitidas.
- **Nota:** la ficha en `candidates.py` apunta hoy a `yolox_nano.pth`; el audit actual confirma que **existe ONNX directo**, por lo que la adquisición de la task 4.1 puede resolverse sin instalar PyTorch.

### 2. RTMDet-Tiny (detector) — Estado B
- **ONNX oficial: NO** distribuido. Existe solo checkpoint PyTorch oficial (`rtmdet_tiny_8xb32-300e_coco_20220902_112414-78e30dcc.pth`).
- **Conversión:** MMDeploy soporta RTMDet → ONNX Runtime. Requiere instalar PyTorch + mmdet + mmdeploy (fuera del alcance del venv de benchmark actual sin instalar nada).
- **Input:** 640×640. Params 4.8M, mAP 41.1. **Licencia:** Apache-2.0.

### 3. PP-PicoDet-S-320 (detector) — Estado A
- **ONNX oficial descargable: SÍ.** PaddleDetection publica ONNX preexportado en su CDN de deploy:
  `https://paddledet.bj.bcebos.com/deploy/third_engine/picodet_s_320_coco.onnx` (verificado 200) y variante LCNet `picodet_s_320_coco_lcnet.onnx` (verificado 200).
- **Input:** 320×320. mAP ~27.1–29.1. Diseñado para edge/ARM (PaddleLite, INT8).
- **Licencia:** Apache-2.0. **Nota:** la URL de `candidates.py` (`paddlemodels.../picodet_s_320_coco.tar.gz`) devolvió 404 en un intento previo; la URL correcta es la de `deploy/third_engine/`, **confirmada**.

### 4. YOLOv8n (referencia AGPL, detector) — Estado C
- **ONNX oficial: NO** se distribuye preexportado; se fabrica desde `yolov8n.pt` con `model.export(format="onnx")`.
- **Input:** 640×640. mAP 37.3, params 3.2M, ~6.2 MB ONNX.
- **Licencia:** **AGPL-3.0 / Enterprise** → permitido SOLO como referencia de benchmark; prohibido en producción/distribución comercial. Etiquetar "solo-benchmark" en todos los resultados.

### 5. DINOv2 ViT-S/14 (embedder) — Estado A
- **ONNX preexportado: SÍ**, en HF por `sefaburak` (repo `dinov2-small-onnx`, feature-extraction, Apache-2.0): archivo `dinov2_vits14.onnx` (~86 MB, verificado por API HF + HTTP 200).
  `https://huggingface.co/sefaburak/dinov2-small-onnx/resolve/main/dinov2_vits14.onnx`
- **Input:** 224×224 (shape fija; export con width y height fijos). **Embedding:** 384-dim (CLS token).
- **Conversión desde origen:** posible vía torch.hub + `torch.onnx.export` (ajustando `MemEffAttention` y `bicubic→bilinear` para ORT), pero no es necesaria si usamos el artefacto preexportado.
- **Licencia:** Apache-2.0 (la base DINOv2 original es Apache-2.0 y el repo HF declara lo mismo).

### 6. CLIP ViT-B/32 (embedder) — Estado B
- **ONNX en repo oficial: NO** en `main` (el árbol oficial `openai/clip-vit-base-patch32` no incluye ONNX; un commit específico `12b36594…` tiene carpeta `onnx`, pero no es la rama de pesos principal).
- **Conversión:** bien soportada. Vía OpenAI `clip.load("ViT-B/32", jit=False)` + `torch.onnx.export` (opset 12+), o HuggingFace Optimum `optimum.exporters.onnx`. Se exportan por separado encoder visual (`IMAGE_EMBEDDING`) y textual.
- **Pre-exportados de terceros disponibles:** p. ej. `rachit9876/CLIP-ONNX` (release `clip_image.onnx` / `clip_text.onnx`), base `openai/clip-vit-base-patch32`.
- **Input:** 224×224. **Embedding:** 512-dim. **Licencia:** MIT.

### 7. MobileNetV3-Large (embedder, candidata adicional) — Estado B
- **ONNX: NO** distribuido; se exporta trivialmente desde TorchVision (`torchvision.models.mobilenet_v3_large(weights=...).eval()` → `torch.onnx.export`).
- **Input:** 224×224. **Embedding:** 1280-dim (última capa); requiere pooling/reducción a 512 si se quiere dimensionalidad comparable, o usar 1280.
- **Tamaño:** ~18 MB FP32; INT8 ~4–5 MB. Diseñado para móvil/edge.
- **Licencia:** Apache-2.0.

---

## Cómo afecta a las tasks del cambio

- **4.1 (YOLOX-Nano, RTMDet-Tiny, PP-PicoDet):** disponibles sin fricción **YOLOX-Nano** (A) y **PP-PicoDet** (A). **RTMDet-Tiny** (B) requiere convertir con PyTorch/MMDeploy. Se podrá avanzar 4.1 (y luego 4.2/7.1) con los ONNX A (YOLOX + PicoDet) sin instalar PyTorch; RTMDet-Tiny y 4.3 (YOLOv8n) quedan condicionados a conversión/export a un entorno que permita instalar PyTorch.
- **5.1 (DINOv2 ViT-S/14 y CLIP ViT-B/32):** DINOv2 disponible como artefacto ONNX preexportado (A). CLIP requiere conversión (B) o un pre-exportado de terceros (MIT). La task 5.1 marca "obtener/exportar" — DINOv2 cubre la parte A directa; CLIP requiere decisión de conversión.
- **5.2 / 7.1:** ejecución de mediciones de embedders y corrida base ONNX CPU — pendientes hasta adquirir los archivos (no ejecutadas en esta auditoría).
- **Ninguna task 4.1/4.2/4.3/5.1/5.2/7.1 se marca como completada** en esta auditoría; solo se documentan la disponibilidad y la vía de adquisición.

---

## Recomendación de adquisición (sin ejecutar aún)

1. Descargar los ONNX **A** directamente (YOLOX-Nano, PP-PicoDet-S-320, DINOv2 ViT-S/14) → cubren la mayoría de candidatos obligatorios con licencia limpia (Apache-2.0).
2. Para CLIP (B): convertir el `.pt` oficial (MIT) mediante torch.onnx/Optimum, o adoptar un pre-exportado de terceros verificando integridad y origen.
3. Para RTMDet-Tiny (B) y YOLOv8n (C): requieren un entorno con PyTorch para exportar; si no es viable instalar PyTorch en el venv de benchmark, documentar como desviación según 4.4.
4. Registro de procedencia/licencia de cada ONNX en `models/provenance.yaml` y actualización de las fichas de `candidates.py` (URLs confirmadas) cuando se confirme la adquisición.

---

## Limitaciones de esta auditoría

- Solo se verificaron URLs de disponibilidad (HTTP 200 / redirección válida), **no** se descargaron ni validaron checksums ni el contenido del grafo ONNX.
- Los tamaños de archivo ONNX (MB) son estimaciones documentales, no mediciones locales.
- Este documento NO reemplaza a `reports/report-card.md`/`results.json` de medición; es la fase documental previa a la adquisición para las tasks 4.x, 5.x y 7.x.
