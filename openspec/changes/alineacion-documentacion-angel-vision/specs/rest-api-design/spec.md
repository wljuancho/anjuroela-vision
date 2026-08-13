## MODIFIED Requirements

### Requirement: Módulo de Validación
El documento SHALL cubrir los endpoints del ciclo de validación: inicio/finalización de validación, sesiones, video oficial, resultados IA, detecciones, comparación con factura, productos no registrados, correcciones del supervisor y decisión final del consolidado. SHALL cubrir además la gestión de intentos de grabación (iniciar, detener, descartar y seleccionar el video oficial) de forma que una sesión finalizada solo tenga un video oficial.

#### Scenario: Endpoints de validación presentes
- **WHEN** un lector revisa el módulo de Validación
- **THEN** SHALL encontrar los endpoints de sesión, video, resultados IA, correcciones y finalización, preservando que la IA solo sugiere y la decisión final es del supervisor

#### Scenario: Reintentos y video oficial en la API
- **WHEN** un lector revisa los endpoints de video del módulo de Validación
- **THEN** SHALL encontrar las operaciones para iniciar/detener intentos de grabación y seleccionar o finalizar el video oficial, garantizando un único video oficial por sesión

### Requirement: Módulo de Inteligencia Artificial
El documento SHALL definir cómo la app móvil se comunica con el microservicio de IA vía la API: estado del procesamiento, streaming de eventos de detección, sugerencias de consolidado y confirmación del supervisor. La IA SHALL entregar resultados temporales que nunca se registran como consolidado final sin confirmación del supervisor.

#### Scenario: La IA solo sugiere
- **WHEN** un lector revisa el módulo de Visión IA
- **THEN** SHALL encontrar que los endpoints entregan sugerencias y resultados de detección y que toda modificación del consolidado exige confirmación del supervisor

#### Scenario: Resultados temporales de IA
- **WHEN** un lector revisa los endpoints de resultados IA
- **THEN** SHALL encontrar que los resultados entregados son temporales y quedan separados del consolidado final aprobado

### Requirement: Sincronización offline
El documento SHALL diseñar los endpoints de sincronización offline para la app Flutter: descarga incremental de catálogos y devoluciones, cola de operaciones pendientes, envío de operaciones locales, tombstones y resolución de conflictos (último valor con `updatedAt` y confirmación del supervisor ante conflictos de cantidades). La sincronización SHALL no sobrescribir la decisión final del supervisor y SHALL registrar la trazabilidad del conflicto.

#### Scenario: Sincronización definida
- **WHEN** un lector revisa el módulo de Sincronización
- **THEN** SHALL encontrar los endpoints de pull y push incremental y la política de conflictos consistente con el modelo Prisma

#### Scenario: La sincronización no sobrescribe lo aprobado
- **WHEN** un lector revisa la política de conflictos de la sincronización
- **THEN** SHALL encontrar que los datos locales de la IA no sobrescriben un consolidado final aprobado por el supervisor y que el conflicto queda trazado

### Requirement: Carga de archivos de video
El documento SHALL diseñar la subida del video oficial de cada sesión de validación: subida por chunks/resumible, metadatos del video, almacenamiento (MinIO/S3) y consulta del video como evidencia. La subida SHALL aplicarse al video oficial que el supervisor selecciona al finalizar la sesión; los intentos temporales previos SHALL ser artefactos locales del dispositivo y no SHALL subirse como videos oficiales.

#### Scenario: Subida de video definida
- **WHEN** un lector revisa el módulo de Validación o Videos
- **THEN** SHALL encontrar los endpoints de inicio de subida, subida de chunk, finalización y consulta/streaming del video

#### Scenario: Solo el video oficial se persiste
- **WHEN** un lector revisa cuáles intentos de grabación se suben y persisten
- **THEN** SHALL encontrar que solo el video oficial seleccionado se sube como evidencia y que los intentos temporales no se convierten en videos oficiales persistidos

### Requirement: Streaming de cámara
El documento SHALL diseñar el streaming de la cámara del móvil hacia el backend y el microservicio IA durante la validación, definiendo el protocolo de transporte (WebSocket/HTTP chunked), la generación del video oficial y el manejo de los reintentos de grabación.

#### Scenario: Streaming de cámara definido
- **WHEN** un lector revisa la sección de streaming
- **THEN** SHALL encontrar el protocolo, los canales y los mensajes del streaming de cámara y su relación con la grabación del video oficial

#### Scenario: Reintentos en el streaming
- **WHEN** un lector revisa el manejo de reintentos de grabación en el streaming
- **THEN** SHALL encontrar cómo un intento detenido se descarta y cómo el intento final se consolida como video oficial

## ADDED Requirements

### Requirement: Resultado temporal de IA y consolidado final en la API
El documento SHALL separar en la API el resultado temporal de IA (detecciones, conteos, comparación y sugerencias) del consolidado final (cantidades aprobadas por el supervisor): los endpoints de resultados IA exponen datos temporales; los endpoints de consolidado conservan el valor final aprobado; el historial de corrección y la auditoría registran la diferencia.

#### Scenario: Endpoints de resultado temporal
- **WHEN** un lector revisa los endpoints que exponen resultados de la IA
- **THEN** SHALL encontrar que dichos resultados se marcan como temporales/sugeridos y no como consolidado final

#### Scenario: Consolidado final aprobado
- **WHEN** un lector revisa los endpoints de guardado/finalización del consolidado
- **THEN** SHALL encontrar que el valor final corresponde a lo aprobado por el supervisor y que las diferencias con el resultado de IA quedan en el historial de corrección

### Requirement: Los endpoints no permiten que la IA decida
El documento SHALL diseñar la API de forma que ningún endpoint permita a la IA aprobar cantidades, modificar el resultado de una devolución o finalizar una validación: todas las operaciones que cambian el consolidado o el estado final SHALL requerir permisos del supervisor y quedan registradas en auditoría.

#### Scenario: Permisos del supervisor en mutaciones
- **WHEN** un lector revisa los permisos de los endpoints que modifican el consolidado o el estado
- **THEN** SHALL encontrar que solo el Supervisor (y según el caso el Administrador) puede ejecutarlos y que la IA no dispone de endpoints de decisión final

#### Scenario: Auditoría de las mutaciones
- **WHEN** un lector revisa los endpoints de consolidado y finalización
- **THEN** SHALL encontrar que toda mutación queda auditada y trazada en el historial de correcciones
