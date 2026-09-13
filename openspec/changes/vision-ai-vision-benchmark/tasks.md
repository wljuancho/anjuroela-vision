## 1. Aislamiento y estructura del benchmark

- [x] 1.1 Crear la estructura `services/vision-ai/benchmarks/` (paquete propio, sin imports desde ni hacia módulos productivos) con subcarpetas `data/`, `models/`, `reports/`
- [x] 1.2 Configurar `.gitignore` local del benchmark para excluir pesos/modelos descargados bajo `benchmarks/models/` manteniendo versionados scripts, manifiestos e informes
- [x] 1.3 Crear `benchmarks/requirements-benchmark.txt` como único manifiesto de dependencias del benchmark y crear un virtualenv dedicado separado del `.venv` productivo (sin tocar `requirements.txt`)
- [x] 1.4 Verificar que ningún módulo productivo (`IDetectionEngine`, `HeadlessDetectionEngine`, pipeline `analyze`, `CompositionRoot`) fue modificado tras el setup

## 2. Datos mínimos controlados

- [x] 2.1 Curar conjunto mínimo de imágenes públicas pequeñas/sintéticas/de prueba suficiente para ejercitar detección y cropping
- [x] 2.2 Crear manifiesto de datos (`benchmarks/data/`) registrando origen y licencia de cada imagen, sin datasets comerciales grandes ni datasets de producción

## 3. Harness de medición

- [x] 3.1 Implementar núcleo de medición con protocolo uniforme: calentamiento fijo, N repeticiones configurables, misma resolución de entrada, cálculo de latencia p50/p95, FPS, tiempo de carga e inferencia
- [x] 3.2 Implementar captura de RAM pico y uso de CPU vía `psutil`, y registro del entorno (CPU, RAM total, runtime y Execution Provider usado por corrida)
- [x] 3.3 Definir esquema de salida `results.json` (datos crudos por corrida, candidato, métricas, EP, condiciones) y generador de informe Markdown a partir de él

## 4. Benchmark de detectores

- [ ] 4.1 Obtener/exportar pesos ONNX de los candidatos obligatorios YOLOX-nano, RTMDet-Tiny y PP-PicoDet registrando procedencia y licencia en una ficha por candidato
- [ ] 4.2 Ejecutar mediciones de cada detector bajo el protocolo del harness sobre el conjunto mínimo (tamaño, RAM, carga, inferencia, FPS, CPU, latencias p50/p95)
- [ ] 4.3 Incluir opcionalmente YOLOv8n/YOLO11n (Ultralytics, AGPL-3.0) SOLO como referencia comparativa, confinado al venv del benchmark y etiquetado "solo-benchmark — prohibido en producción" en todos los resultados
- [x] 4.4 Documentar cualquier desviación del protocolo (p. ej., candidato sin exportación ONNX razonable) en observaciones

## 5. Benchmark de embedders

- [ ] 5.1 Obtener/exportar DINOv2 ViT-S/14 y CLIP ViT-B/32 (baseline) en formato común y registrar licencias
- [ ] 5.2 Ejecutar mediciones sobre crops del conjunto mínimo: dimensiones del embedding, tamaño, tiempo de inferencia, RAM, latencia p50/p95
- [x] 5.3 Investigar si existe una candidata de embedding claramente más ligera/adecuada y, si existe, incorporarla como candidata adicional documentada (MobileNetV3-Large, Apache-2.0, 1280-dim, ~18MB — documentada como candidata adicional ligera)

## 6. Simulación de búsqueda vectorial

- [x] 6.1 Generar catálogo simulado de ≥5.000 embeddings de referencia con los embedders candidatos (+ ruido controlado si se requiere volumen), en proceso y en CPU
- [x] 6.2 Medir escenarios 5.000×1 y 5.000×5 embeddings: tiempo de búsqueda, RAM, top-k, producto punto vs coseno
- [x] 6.3 Implementar escenario opcional de 25.000 vectores tras feature flag y baseline exacta NumPy con índice ligero opcional (FAISS CPU/hnswlib) solo si se instala sin fricción en Windows

## 7. Evaluación de runtimes

- [ ] 7.1 Establecer corrida base con ONNX Runtime en CPU para todos los candidatos medidos
- [x] 7.2 Intentar OpenVINO Execution Provider en el hardware disponible; registrar viabilidad/no viabilidad y usar fallback CPU garantizado sin descartar candidatos

## 8. Portabilidad Android (solo investigación documental)

- [x] 8.1 Redactar notas documentales ONNX → LiteRT/TFLite por candidato: ruta de conversión, tamaño esperado, cuantización INT8, compatibilidad y restricciones, sin instalar herramientas Android salvo lo estrictamente necesario para el benchmark

## 9. Licencias y costos

- [x] 9.1 Completar ficha por candidato: licencia, implicaciones para producto comercial, permiso de distribución, permiso de uso en producción (atención especial a Ultralytics/AGPL)
- [x] 9.2 Registrar evaluación de costos: open source, gratuito, ejecución local, sin APIs comerciales/cloud/servidores vectoriales

## 10. Informe comparativo final

- [x] 10.1 Generar tabla única comparable con columnas: modelo, tamaño, RAM, latencia p50, latencia p95, FPS, CPU, aceleración, licencia, compatibilidad futura Android, observaciones — cubriendo Detector A vs B vs C y DINOv2 vs CLIP
- [x] 10.2 Redactar informe final en `benchmarks/reports/`: metodología, entorno, datos usados, resultados, criterios de decisión fundamentados SIN declarar ganador definitivo y advertencia explícita "BENCHMARK ≠ PRODUCCIÓN"

## 11. Validación y cierre

- [x] 11.1 Re-ejecutar al menos un escenario completo desde cero verificando reproducibilidad de `results.json` e informe
- [x] 11.2 Ejecutar suite de tests existente (167 tests) confirmando que siguen en verde y que ninguna prueba productiva cambió
- [x] 11.3 Confirmar con `git status --short` que solo existen archivos nuevos bajo `openspec/` y `services/vision-ai/benchmarks/`, sin modificaciones en código productivo, `requirements.txt` ni Android
