## Why

La documentación de Angel Vision (dominio, casos de uso, modelo Prisma, API REST y arquitectura funcional de IA) contiene inconsistencias que deben corregirse antes de iniciar la implementación de Prisma, backend e IA: la regla del video oficial no diferencia intentos temporales, no está explícito que la IA trabaja en tiempo real simultánea a la cámara, faltan definiciones de memoria espacial temporal, inferencia controlada, pacas vs unidades y la separación entre resultado temporal de IA y consolidado final.

## What Changes

- **Corregir en los documentos existentes** (sin crear copias ni renombrar archivos) las reglas del video: múltiples intentos temporales de grabación durante la sesión, pero **un único video oficial por sesión** al finalizar; los intentos temporales no persisten como videos oficiales.
- **Corregir la descripción de la IA**: trabaja en tiempo real con la cámara (no analiza un video subido al final), nunca decide, solo detecta/clasifica/rastrea/cuenta provisionalmente/compara/sugiere con confianza; memoria espacial temporal; inferencia controlada con confirmación; reglas de paca/unidad.
- **Separar resultado temporal de IA vs consolidado final**: el supervisor revisa y decide; toda corrección queda auditada en historial.
- **Definir productos no esperados y desconocidos**: la IA los detecta e intenta identificar; el supervisor decide registrarlos/agregarlos al consolidado.
- **Reforzar offline-first**: el móvil conserva sesión, resultados temporales, detecciones y eventos; la sincronización nunca sobrescribe la decisión final del supervisor.
- **Alinear el modelo Prisma, los casos de uso y la API REST** con estas reglas, sin agregar entidades sin justificación (especialmente revisar el diseño de `video`).
- **Corregir la arquitectura funcional de IA** (docx) para que quede explícito que la IA no es un chatbot general y solo procesa el contexto de validación.
- Actualizar las versiones internas de los documentos a **v1.1** con su fecha e historial, manteniendo los nombres físicos.
- No se implementa código de negocio ni se cambia la arquitectura general.

## Capabilities

### New Capabilities
- `vision-ai-architecture`: Requisitos del documento canónico de arquitectura funcional de IA de Angel Vision: pipeline en tiempo real cámara→IA, IA solo sugiere (nunca decide), memoria espacial temporal, inferencia controlada, alcance limitado al contexto de validación, y entregables (MD/DOCX) alineados con dominio, casos de uso y API.

### Modified Capabilities
- `business-domain`: Cambian los requisitos de Reglas de negocio (video oficial vs intentos temporales), Casos especiales (productos no esperados/desconocidos, inferencia controlada, offline), Responsabilidades de la IA (tiempo real, memoria espacial temporal, pacas/unidades, nunca decide), Flujo completo del negocio (cámara+IA simultáneos) y Responsabilidades del Sistema (evidencia de video oficial).
- `use-cases`: Cambian los requisitos de los casos de uso de Captura de Video (intentos/reintentos y video oficial), Procesamiento IA, Detección de Productos, Comparación Factura, Productos No Registrados, Guardar/Finalizar Consolidado y Sincronización, para eliminar cualquier afirmación de que la IA decide.
- `prisma-data-model`: Cambia el requisito del diseño de la entidad `video` (intentos temporales locales vs único video oficial por sesión, sin complejidad innecesaria) y la estrategia offline/sincronización coherente con la regla.
- `rest-api-design`: Cambian los requisitos de los endpoints de video, validación, visión IA, consolidados y sincronización para reflejar la separación resultado temporal vs consolidado final, la regla de un video oficial y que la IA nunca decide.

## Impact

- **Documentación**: se modifican directamente `documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.{md,docx}`, `documentacion/Casos_de_Uso_Angel_Vision_v1.0.{md,docx}`, `documentacion/Modelo_Prisma_Angel_Vision_v1.0.{md,docx}`, `documentacion/API_REST_Angel_Vision_v1.0.{md,docx}`, `documentacion/Angel_Vision_Arquitectura_Funcional_IA_v1.0.docx`, `documentacion/Angel_Vision_Dominio_del_Negocio_v1.0.docx` y `documentacion/AV-DOC-004_Modelo_del_Dominio_Angel_Vision_v1.0.docx`. Sin copias, sin renombramientos.
- **Scripts**: se actualizan los generadores de DOCX en `scratch/` (sin nuevos documentos).
- **Sin cambios de código**: no se tocan `apps/`, `services/`, `infrastructure/`, ni `docker-compose*.yml`.
- **OpenSpec**: se actualizan las specs principales de business-domain, use-cases, prisma-data-model y rest-api-design; se crea vision-ai-architecture.
