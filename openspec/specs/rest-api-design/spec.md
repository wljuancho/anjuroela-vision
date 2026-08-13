## Purpose

Especifica el documento canónico de diseño de la API REST de Angel Vision: estructura, cobertura completa de endpoints por módulo, convenciones RESTful, seguridad JWT por roles, sincronización offline, uploads, streaming y realtime, consistente con el dominio, los casos de uso, el modelo Prisma y el modelo ER existentes.

## Requirements

### Requirement: Propósito del documento
El documento SHALL declarar su propósito: definir de forma canónica y completa la API REST de Angel Vision para la validación de devoluciones asistida por visión artificial, sirviendo como contrato de integración para el backend NestJS y los clientes Flutter (móvil) y React (web), sin reemplazar al ERP y sin que la IA tome decisiones finales.

#### Scenario: Se declara el propósito
- **WHEN** un lector abre la sección "Propósito y alcance" del documento
- **THEN** SHALL encontrar la descripción del propósito, el alcance cubierto (toda la API del sistema) y la aclaración de que la decisión final es humana

### Requirement: Consistencia con el dominio, casos de uso y modelo de datos
El documento SHALL ser consistente con el dominio documentado (`documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.md`), los casos de uso (`documentacion/Casos_de_Uso_Angel_Vision_v1.0.md`), el modelo Prisma (`documentacion/Modelo_Prisma_Angel_Vision_v1.0.md`) y el ER de 26 tablas (`documentacion/angel_vision.drawio.html`): SHALL no inventar entidades, operaciones ni relaciones que contradigan los existentes.

#### Scenario: Referencias coherentes
- **WHEN** un lector revisa las secciones "Entidad afectada" y "Caso de uso relacionado" de cada endpoint
- **THEN** SHALL encontrar solo entidades del modelo existente y casos de uso del catálogo documentado

### Requirement: Diseño RESTful compatible con NestJS, OpenAPI 3 y Swagger
El documento SHALL definir la API como RESTful (recursos, verbos HTTP, códigos de estado, stateless) implementable en NestJS con decoradores de OpenAPI 3, Swagger tags por módulo y DTOs con validación (class-validator), sin implementar controladores ni servicios.

#### Scenario: Cada endpoint definido en formato REST
- **WHEN** un lector revisa cualquier endpoint del documento
- **THEN** SHALL encontrar método HTTP, ruta, request, response, errores, permisos y validaciones en formato compatible con OpenAPI 3

### Requirement: Actores y roles del sistema
El documento SHALL definir los roles de acceso del sistema consistentes con el dominio: Operador ERP, Supervisor y Administrador, con sus permisos sobre los recursos de la API.

#### Scenario: Permisos por rol
- **WHEN** un lector revisa la sección de autenticación y autorización
- **THEN** SHALL encontrar la matriz de permisos por rol y la política de acceso a cada módulo de la API

### Requirement: Autenticación con JWT
El documento SHALL diseñar la autenticación mediante JWT: flujo de login, token de acceso, token de refresco, revocación/rotación, expiración y manejo de sesiones de dispositivo móvil, consistente con las entidades de sesión y token del modelo Prisma.

#### Scenario: Flujo de autenticación definido
- **WHEN** un lector revisa el módulo de autenticación
- **THEN** SHALL encontrar los endpoints de login, refresh y logout con sus request, response, errores y permisos

### Requirement: Versionado de la API
El documento SHALL definir la estrategia de versionado de la API (ruta `/api/v1`, compatibilidad, deprecación) y el esquema de la ruta base.

#### Scenario: Versionado declarado
- **WHEN** un lector revisa la sección de convenciones
- **THEN** SHALL encontrar la estrategia de versionado y cómo los clientes detectan versiones incompatibles

### Requirement: Convenciones transversales
El documento SHALL definir las convenciones transversales de la API: formato de fechas, identificadores (UUID/CUID), nombres de recursos en kebab-case plural, formato de errores estandarizado, paginación, filtros y ordenamiento para endpoints de listado.

#### Scenario: Convenciones aplicadas
- **WHEN** un lector revisa las convenciones
- **THEN** SHALL encontrar las reglas de paginación (page/limit o cursor), filtros, ordenamiento y el contrato de errores aplicables a todos los módulos

### Requirement: Códigos HTTP y manejo de errores
El documento SHALL catalogar los códigos HTTP usados por la API (200, 201, 202, 204, 400, 401, 403, 404, 409, 422, 500, 503, entre otros) y definir un cuerpo de error estándar con código, mensaje, detalles de validación y trazabilidad.

#### Scenario: Errores estandarizados
- **WHEN** un lector revisa la sección de errores
- **THEN** SHALL encontrar el contrato de error estándar y las condiciones que producen cada código HTTP

### Requirement: Módulos de la API
El documento SHALL agrupar los endpoints por módulos de negocio consistentes con la arquitectura modular de NestJS y los contextos delimitados del dominio (Autenticación, Usuarios, Catálogos, Vehículos, Devoluciones, Validación, Visión IA, Consolidados, Reportes, Sincronización, Auditoría, Configuración).

#### Scenario: Cobertura por módulos
- **WHEN** un lector revisa la estructura de la API
- **THEN** SHALL encontrar cada módulo con sus endpoints, Swagger tag y relación con los casos de uso

### Requirement: Formato estándar por endpoint
Cada endpoint SHALL documentarse con: método HTTP, ruta, descripción, request (parámetros, query, body), response (código, body), errores, permisos por rol, validaciones, entidad afectada y caso de uso relacionado.

#### Scenario: Atributos completos por endpoint
- **WHEN** un lector revisa cualquier endpoint del catálogo
- **THEN** SHALL encontrar los 10 atributos definidos sin omitir ninguno

### Requirement: Módulo de Devoluciones y catálogos
El documento SHALL cubrir los endpoints de importación de Excel del ERP, creación y consulta de devoluciones, detalles de devolución y su relación con vehículos.

#### Scenario: Endpoints de devoluciones presentes
- **WHEN** un lector revisa el módulo de Devoluciones
- **THEN** SHALL encontrar los endpoints para cargar el Excel, listar, consultar y consultar detalles de devoluciones con sus permisos y validaciones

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

### Requirement: Carga de archivos Excel
El documento SHALL diseñar la subida de Excel de devoluciones del ERP: formato multipart, validación del archivo, procesamiento asíncrono, consulta del estado de importación y manejo de errores de filas.

#### Scenario: Subida de Excel definida
- **WHEN** un lector revisa el módulo de Devoluciones o Importación
- **THEN** SHALL encontrar el endpoint de subida multipart, el estado asíncrono del procesamiento y la consulta del resultado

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

### Requirement: Eventos en tiempo real
El documento SHALL definir los canales WebSocket y los eventos SSE necesarios: notificaciones de procesamiento IA, progreso de sincronización, estado de importación de Excel, eventos de auditoría y alertas al supervisor.

#### Scenario: Realtime definido
- **WHEN** un lector revisa la sección de tiempo real
- **THEN** SHALL encontrar los canales WebSocket y los eventos SSE con sus mensajes, destinatarios y permisos

### Requirement: Auditoría y trazabilidad
El documento SHALL cubrir los endpoints de auditoría y trazabilidad: consulta de eventos de dominio y del historial de correcciones del supervisor.

#### Scenario: Endpoints de auditoría presentes
- **WHEN** un lector revisa el módulo de Auditoría
- **THEN** SHALL encontrar los endpoints de consulta de eventos y de historial de correcciones con sus permisos

### Requirement: Reportes y dashboard
El documento SHALL cubrir los endpoints de reportes, estadísticas y dashboard para el Administrador, con agregaciones por período, vehículo, producto y supervisor.

#### Scenario: Endpoints de reportes presentes
- **WHEN** un lector revisa el módulo de Reportes
- **THEN** SHALL encontrar los endpoints de resúmenes y agregaciones con sus permisos restringidos al Administrador

### Requirement: Diagramas Mermaid
El documento SHALL incluir diagramas Mermaid: un diagrama de arquitectura de integración (clientes, backend, IA, almacenamiento), un diagrama de flujo de autenticación, un diagrama de sincronización offline y un diagrama del flujo de validación con la cámara.

#### Scenario: Diagramas renderizables
- **WHEN** un lector abre el documento en un visor compatible con Mermaid
- **THEN** SHALL encontrar los diagramas correctamente definidos

### Requirement: Entregable Markdown canónico
El sistema SHALL entregar el documento en `documentacion/API_REST_Angel_Vision_v1.0.md` con la estructura completa del diseño, sin modificar ningún archivo existente del repositorio.

#### Scenario: Documento creado sin tocar archivos existentes
- **WHEN** el cambio se implementa
- **THEN** SHALL existir el archivo Markdown con todas las secciones y no SHALL haberse modificado ningún archivo preexistente

### Requirement: Entregable DOCX equivalente
El sistema SHALL entregar además una versión `documentacion/API_REST_Angel_Vision_v1.0.docx` con contenido equivalente al Markdown (mismas secciones, títulos, tablas y viñetas), generada mediante un script auxiliar en `scratch/`.

#### Scenario: DOCX generado
- **WHEN** la implementación del cambio finaliza
- **THEN** SHALL existir el archivo `.docx` con el mismo contenido que el Markdown canónico

### Requirement: Sin implementación en el repositorio
El cambio SHALL ser estrictamente documental: no SHALL implementar controladores, servicios, DTOs ni clientes HTTP en `apps/`, ni modificar el schema Prisma ni la configuración del backend.

#### Scenario: Solo documentación
- **WHEN** finaliza la implementación del cambio
- **THEN** SHALL solo existir los entregables de documentación y el script generador, sin cambios en el código del repositorio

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
