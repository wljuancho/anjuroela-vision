## Why

El dominio del negocio de Angel Vision está disperso en tres documentos Word (`documentacion/Angel_Vision_Dominio_del_Negocio_v1.0.docx`, `AV-DOC-004_Modelo_del_Dominio_Angel_Vision_v1.0.docx`, `Angel_Vision_Arquitectura_Funcional_IA_v1.0.docx`) y en el modelo entidad-relación de `documentacion/angel_vision.drawio.html` (26 tablas). No existe un único documento versionable, diff-friendly y consolidado que capture el dominio completo (objetivo, actores, contextos delimitados, agregados, entidades, objetos valor, eventos, reglas, estados y responsabilidades IA/Supervisor/Sistema) sobre el modelo ER existente. Ese documento es la base del lenguaje ubicuo para todo desarrollo futuro (backend NestJS, web, móvil e IA).

## What Changes

- Crear `documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.md`: documento canónico del dominio del negocio con las 17 secciones requeridas (objetivo, actores, responsabilidades, contextos delimitados, agregados, entidades, objetos valor, eventos de dominio, reglas de negocio, casos especiales, flujo completo, máquina de estados, responsabilidades IA/Supervisor/Sistema, diagrama Mermaid y recomendaciones futuras).
- Crear `documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.docx`: versión Word equivalente generada a partir del Markdown (mismas 17 secciones, estilos de títulos, tablas y viñetas), mediante un script auxiliar en `scratch/`.
- **No se modifica ningún archivo existente**: el cambio es 100% aditivo (solo agrega los dos documentos y el script).
- **No se escribe código de negocio, no se generan endpoints ni Prisma**: el documento trabaja sobre el modelo ER existente sin inventar entidades.
- El documento SHALL ser consistente con el modelo ER de 26 tablas y preservar el lenguaje ubicuo de `AV-DOC-004` (Devolución, Referencia, Validación, Sesión de Validación, Consolidado Temporal, Consolidado Final, Evidencia).

## Capabilities

### New Capabilities
- `business-domain`: Documentación del dominio del negocio de Angel Vision (objetivo, actores, contextos delimitados, agregados, entidades, objetos valor, eventos, reglas, máquina de estados y responsabilidades de IA/Supervisor/Sistema), consistente con el modelo ER existente, entregada como Markdown canónico y DOCX equivalente.

### Modified Capabilities

<!-- Ninguna spec existente cambia de requisitos -->

## Impact

- **Código**: Ninguno de producción. Solo se agrega un script auxiliar `scratch/generar_dominio_docx.py`.
- **Documentación**: Nuevos archivos `documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.md` y `.docx`.
- **Dependencias**: `python-docx` se instala solo en el entorno de desarrollo para generar el `.docx` (no se modifica `requirements.txt`).
- **Archivos existentes**: No se modifican; el modelo ER (`angel_vision.drawio.html`) y los `.docx` originales permanecen intactos.
- **Arquitectura**: Establece el lenguaje ubicuo y el mapa de contextos delimitados que guiará los futuros cambios de backend, web, móvil e IA.
