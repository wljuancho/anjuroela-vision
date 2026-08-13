## Context

Ver proposal.md - Why. La documentación existente de Angel Vision (dominio, casos de uso, modelo Prisma, API REST y arquitectura de IA) fue generada en cambios anteriores y quedó desalineada con las reglas de negocio definitivas: regla del video oficial (intentos temporales vs video único), IA en tiempo real (no analiza un video subido), IA que nunca decide, memoria espacial temporal, inferencia controlada, pacas vs unidades, productos no esperados/desconocidos, separación resultado temporal de IA vs consolidado final y offline-first sin sobrescritura de la decisión humana.

Estado actual relevante:
- Existen 7 documentos físicos a corregir en `documentacion/` (MD+DOCX para dominio, casos de uso, modelo Prisma y API REST; DOCX sin MD para `Angel_Vision_Arquitectura_Funcional_IA_v1.0.docx`, `Angel_Vision_Dominio_del_Negocio_v1.0.docx` y `AV-DOC-004_Modelo_del_Dominio_Angel_Vision_v1.0.docx`).
- Los DOCX se generan con python-docx vía scripts en `scratch/` (patrón establecido en `scratch/generar_api_rest_docx.py`).
- Las specs principales ya sincronizadas son `openspec/specs/business-domain/spec.md`, `use-cases/spec.md`, `prisma-data-model/spec.md` y `rest-api-design/spec.md`.
- Hay 12 fallos de validación preexistentes de specs de motores IA y otras, ajenos a este cambio.
- Restricción del usuario: NO crear copias ni renombrar archivos; modificar directamente los archivos existentes.

## Goals / Non-Goals

**Goals:**
- Corregir y alinear en su lugar los 7 documentos de `documentacion/` con las reglas del negocio definitivas.
- Mantener coherencia entre los documentos (dominio, casos de uso, Prisma, API, IA) y con el modelo ER existente (`documentacion/angel_vision.drawio.html`).
- Actualizar las versiones internas a v1.1 (estado, fecha, historial) manteniendo nombres físicos.
- Sincronizar las specs principales modificadas y crear la spec `vision-ai-architecture`.
- Entregar un informe final con los 10 puntos solicitados (archivos modificados, cambios, contradicciones, decisiones, impacto, pendientes humanos y confirmación de cero copias).

**Non-Goals:**
- No implementar código de negocio (no YOLO/ByteTrack/PaddleOCR, no migraciones, no `apps/`, no `services/`, no `infrastructure/`, no Docker).
- No crear documentos nuevos ni copias duplicadas de los existentes.
- No modificar el diagrama ER (`angel_vision.drawio.*`): la regla del video oficial (un video por sesión) ya es compatible con el ER actual.
- No ejecutar `openspec validate --all` como criterio de aprobación (12 fallos preexistentes ajenos); se valida solo este cambio.

## Decisions

**D1. Orden de corrección: dominio → casos de uso → Prisma → API → IA.**
El dominio es la fuente de verdad. Cada documento posterior referencia al anterior; corregir en este orden evita propagar inconsistencias. Los documentos legados (`Angel_Vision_Dominio_del_Negocio_v1.0.docx`, `AV-DOC-004_Modelo_del_Dominio_Angel_Vision_v1.0.docx`) se alinean contra el dominio canónico (MD).
- Alternativa considerada: corregir cada documento en paralelo por tema. Descartada por riesgo de contradicciones cruzadas entre entregables.

**D2. Edición directa sin copias; DOCX regenerado desde el MD corregido.**
Para cada pareja MD+DOCX: primero se corrige el `.md` (fuente canónica) y luego se regenera el `.docx` con el script python-docx existente del mismo documento (siguiendo `scratch/generar_api_rest_docx.py`), preservando las mismas secciones. Para los DOCX sin MD (`Angel_Vision_Arquitectura_Funcional_IA_v1.0.docx`, `Angel_Vision_Dominio_del_Negocio_v1.0.docx`, `AV-DOC-004_Modelo_del_Dominio_Angel_Vision_v1.0.docx`) se editan en su lugar con python-docx (apertura, sustitución de párrafos, guardado) manteniendo el formato, y se aplican las mismas reglas de contenido.
- Alternativa: extraer texto, regenerar desde cero. Descartada porque perdería el formato/estilos del docx original.

**D3. Regla del video oficial como invariante.**
En todos los documentos: una sesión de validación puede tener múltiples intentos temporales de grabación (archivos locales/temporales durante la sesión), pero al finalizar existe como máximo UN video oficial por sesión, que es la evidencia persistida. No se modifica el ER (`video` mantiene unicidad por sesión) ni se añade complejidad al modelo Prisma.
- Alternativa: modelar intentos como entidad. Descartada: contradice el pedido de no añadir complejidad innecesaria.

**D4. Lenguaje "la IA nunca decide".**
Toda afirmación en la que la IA "aprueba", "decide", "finaliza" o "modifica la devolución" se reescribe como: detecta, clasifica, rastrea, cuenta provisionalmente, compara, infiere con confianza y sugiere; el supervisor decide. El resultado de IA es temporal y se separa del consolidado final aprobado, con historial de corrección auditado.

**D5. Sincronización offline-first sin sobrescritura.**
En dominio, casos de uso, Prisma y API se documenta: el móvil conserva localmente la sesión, resultados temporales, detecciones, conteos, eventos y los intentos de video; al reconectar sincroniza; la IA nunca sobrescribe el consolidado final aprobado por el supervisor y el conflicto queda trazado.

**D6. Contenido IA alineado al pipeline real.**
`Angel_Vision_Arquitectura_Funcional_IA_v1.0.docx` se corrige para describir el pipeline en tiempo real (CÁMARA→FRAME→PREPROCESAMIENTO→DETECCIÓN→CLASIFICACIÓN→TRACKING→MEMORIA ESPACIAL→IDENTIFICACIÓN PACA/UNIDAD→CONTEO→COMPARACIÓN→CONFIANZA→SUGERENCIA→RESULTADO TEMPORAL→CONSOLIDADO→SUPERVISOR→CONSOLIDADO FINAL), que la IA no es un chatbot, y la comunicación por eventos/streaming con `services/vision-ai` desacoplado del backend.

**D7. Versión interna v1.1.**
Cada documento actualiza portada/encabezado: versión v1.1, estado (por ejemplo "Aprobado"), fecha, historial de cambios (v1.0 → v1.1 con motivo "Alineación de reglas de negocio"). Nombres físicos intactos.

**D8. Actualización de specs principales.**
Al archivar el cambio (flujo estándar de OpenSpec) se aplican los deltas a `openspec/specs/{business-domain,use-cases,prisma-data-model,rest-api-design}/spec.md` (sincronización) y se crea `openspec/specs/vision-ai-architecture/spec.md`, para que el repositorio siga reflejando las reglas corregidas. No es tarea de implementación.

## Risks / Trade-offs

- **Pérdida de formato al regenerar DOCX** → Los scripts reutilizan los existentes (mismas secciones, títulos, tablas y viñetas) y se verifica la paridad de secciones MD↔DOCX; para los DOCX sin MD se edita en su lugar con python-docx sin reconstruir el archivo.
- **Contradicciones entre documentos legados y canónicos** → El MD canónico de cada tema manda; los DOCX legados se alinean al canónico y las contradicciones se listan en el informe final.
- **Posible desfase entre el ER (drawio) y el texto** → No se toca el ER; si la corrección descubre un desfase real, se documenta en el informe final como pendiente de decisión humana, sin modificar el diagrama.
- **12 fallos de validación preexistentes en specs ajenas** → No se corrigen en este cambio; la validación se limita al cambio `alineacion-documentacion-angel-vision` y se documenta que son preexistentes.
