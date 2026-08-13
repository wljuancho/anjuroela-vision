## Context

El proyecto tiene documentados el dominio del negocio, los casos de uso y el modelo Prisma/PostgreSQL de 26 tablas. La arquitectura es un monolito modular NestJS (módulos Auth, Users, Products, Invoices, Returns, Reports, Vision, Audit, Notifications, Settings) con un microservicio de IA en FastAPI, gateway Nginx, PostgreSQL, Redis y MinIO. Las apps son Flutter (móvil, offline-first) y React (web). Falta el contrato REST que las integra.

Ver proposal.md para la motivación completa del cambio.

## Goals / Non-Goals

**Goals:**
- Diseñar la API REST completa de Angel Vision como documento canónico (MD + DOCX).
- Contrato consumible por NestJS (implementación futura) y por Flutter/React.
- Cubrir REST, JWT/roles, sincronización offline, Excel, video, streaming de cámara y realtime (WebSocket/SSE).
- Seguir el patrón de entregables documentales ya usado en Dominio, Casos de Uso y Modelo Prisma.

**Non-Goals:**
- No implementar controladores, servicios, DTOs, guards ni clientes HTTP.
- No generar el archivo OpenAPI YAML ejecutable (queda como referencia en el documento).
- No definir el pipeline de entrenamiento de la IA ni sus endpoints internos FastAPI (se exponen solo los puertos que el backend expone).
- No tocar el schema Prisma ni la infraestructura existente.

## Decisions

1. **Ruta base `/api/v1` con versionado por URI.** Se prefiere versionado por URI porque es explícito, simple para Flutter/React y común en APIs de negocio. Alternativa descartada: versionado por header/cabecera (`Accept: application/vnd.angelvision.v1+json`), que oculta la versión y complica el debugging en móvil.
2. **JWT de acceso (corto) + refresh token rotativo.** El refresh token se almacena como sesión de dispositivo en BD, lo que permite revocación y logout multi-dispositivo, y es consistente con las entidades de token/sesión del modelo Prisma. Alternativa descartada: refresh token opaco en tabla sin relación con dispositivo.
3. **Sincronización offline con pull incremental (cursor de `updatedAt`) y push con cola + tombstones.** Política de conflicto: último valor gana con `updatedAt`; en cantidades del consolidado se exige confirmación del supervisor (recurso de conflicto). Alternativa descartada: version vector clocks (sobrediseño para un solo supervisor por devolución).
4. **Upload de video por chunks resumibles** con endpoint de inicio (firma/URL pre-firmada MinIO), subida de partes y finalización. Alternativa descartada: multipart monolítico, inviable para videos largos en móvil.
5. **Streaming de cámara vía WebSocket bidireccional** (frames) hacia el backend, que reenvía al microservicio IA por WebSocket interno; el video oficial se graba en MinIO vía upload por chunks en paralelo. Alternativa descartada: HTTP chunked unidireccional, insuficiente para comandos de control de la cámara/IA.
6. **Eventos en tiempo real mixtos:** SSE para eventos de lectura (progreso de importación/sincronización, detecciones IA) y WebSocket para canales bidireccionales (streaming de cámara, comando a la IA). Alternativa descartada: usar WebSocket para todo, innecesariamente pesado para notificaciones unidireccionales.
7. **Paginación por cursor para recursos en crecimiento** (eventos, auditoría, operaciones de sincronización) y `page/limit` para catálogos. Alternativa descartada: solo page/limit, pierde rendimiento en colas largas.
8. **Cuerpo de error estándar** `{ error: { code, message, details[], requestId, timestamp } }` con códigos HTTP RESTful y códigos de dominio legibles por el cliente. Alternativa descartada: error plano sin detalles de validación, dificulta el UX móvil.
9. **Formato de documentación:** una sección por módulo con tablas por endpoint (método, ruta, request, response, errores, permisos, validaciones, entidad, caso de uso), diagramas Mermaid y una sección de "Estructura completa de la API" final que consolida todo por módulos.
10. **Script de generación DOCX** en `scratch/` (Python + python-docx) siguiendo el patrón de los scripts auxiliares de los entregables previos, convirtiendo el Markdown canónico a DOCX con títulos, tablas y viñetas.

## Risks / Trade-offs

- **Documento extenso** → Mitigación: estructura por módulos con tablas densas y una sección final resumida; el detalle por endpoint se mantiene uniforme (10 atributos).
- **Desalineación con el schema Prisma** → Mitigación: cada endpoint referencia la entidad del modelo existente; revisión contra `Modelo_Prisma_Angel_Vision_v1.0.md` durante la escritura.
- **Conflictos offline en cantidades** → Mitigación: recurso de conflicto con confirmación explícita del supervisor, nunca resolución automática silenciosa.
- **Coste del streaming WebSocket en la red móvil** → Mitigación: compresión/JPEG de frames y comandos de control de calidad desde el backend.
- **Cambio estrictamente documental** → Mitigación: no se toca ningún archivo de código; solo los entregables MD/DOCX y el script en `scratch/`.
