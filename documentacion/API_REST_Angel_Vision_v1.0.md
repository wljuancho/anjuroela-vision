# API REST Angel Vision

| Campo | Valor |
| --- | --- |
| **Documento** | API REST Angel Vision |
| **Versión** | v1.1 |
| **Estado** | Aprobado |
| **Fuentes** | `Dominio_del_Negocio_Angel_Vision_v1.0.md`, `Casos_de_Uso_Angel_Vision_v1.0.md`, `Modelo_Prisma_Angel_Vision_v1.0.md`, `angel_vision.drawio.html`, `ARCHITECTURE.md` |
| **Tecnología** | REST + NestJS + OpenAPI 3 + Swagger + JWT |
| **Última actualización** | 2026-08-13 |
| **Historial** | v1.0 (2026-08-12): documento canónico inicial. v1.1 (2026-08-13): alineación con el dominio v1.1 (intentos temporales de grabación reemplazables con un único video oficial por sesión que se sube al finalizar, resultado temporal de IA vs consolidado final en la API, sincronización que no sobrescribe la decisión final del supervisor, ningún endpoint permite que la IA decida). |

---

## 1. Propósito y alcance

El presente documento define de forma **canónica y completa** la **API REST de Angel Vision**, sistema de apoyo para la validación de devoluciones de mercancía mediante visión artificial. Constituye el **contrato de integración** entre el backend **NestJS**, las apps **Flutter** (móvil, offline-first) y **React** (web), el microservicio **Vision AI** (FastAPI) y los sistemas de almacenamiento (MinIO/S3).

El alcance cubre **todos los módulos de la API** a lo largo del ciclo de vida de una devolución: autenticación y autorización, catálogos, importación de Excel, validación en campo con IA en tiempo real, consolidados, sincronización offline, reportes, auditoría, configuración y entrenamiento de modelos.

**Principios rectores:**

- Angel Vision **no reemplaza al ERP**: las devoluciones provienen exclusivamente del ERP vía Excel.
- El sistema **no toma decisiones finales**: la IA analiza y sugiere; el supervisor siempre tiene la última decisión.
- La IA **nunca modifica los datos finales** de la devolución; únicamente genera evidencia y recomendaciones.
- La IA produce un **resultado temporal**; el **consolidado final** siempre lo aprueba el supervisor.
- Durante la validación pueden existir **varios intentos temporales de grabación** (reemplazables); al finalizar solo existe **un video oficial por sesión**, que es el que se sube y se conserva como evidencia.
- El sistema **funciona sin conexión (offline-first)** y sincroniza cuando vuelve la conectividad; la sincronización **nunca sobrescribe la decisión final del supervisor**.
- Toda validación queda respaldada por **evidencia en video** y toda modificación queda **auditada**.

## 2. Actores y roles

| Actor | Rol en la API | Alcance |
| --- | --- | --- |
| **Operador ERP** | `OPERADOR_ERP` | Carga y confirma la importación del Excel de devoluciones. |
| **Supervisor** | `SUPERVISOR` | Lista devoluciones asignadas, ejecuta la validación, revisa el consolidado y toma la decisión final. |
| **Administrador** | `ADMINISTRADOR` | Administra usuarios, roles, catálogos, vehículos, configuración, modelos IA, reportes y auditoría. |
| **Microservicio IA** | Servicio a servicio (`X-API-Key` / mTLS) | Publica detecciones, resultados y sugerencias vía los puertos expuestos. **Solo sugiere, nunca decide.** |

## 3. Fundamentos técnicos

- **Estilo**: RESTful puro sobre recursos sustantivos en **kebab-case plural** (`/returns`, `/references`, `/consolidado-lines`). Se usa POST para acciones de dominio que no son CRUD de recurso (transiciones de estado: `/validation/start`, `/assign`).
- **Backend**: **NestJS** modular. Cada módulo NestJS (`AuthModule`, `UsersModule`, `CatalogModule`, `ReturnsModule`, `ValidationModule`, `VisionModule`, `SyncModule`, `ReportsModule`, `AuditModule`, `SettingsModule`) expone su propio `Controller`, DTOs con **class-validator**, y anotaciones **@nestjs/swagger**.
- **Documentación interactiva**: **Swagger UI** en `GET /api/docs` y especificación OpenAPI 3 en `GET /api/docs-json`.
- **Clientes**: Flutter (Dio) y React (axios) consumen el mismo contrato; el móvil conserva caché local (Hive) para operación offline.
- **Transporte**: HTTP/1.1 (REST), WebSocket (streaming de cámara y canales bidireccionales), SSE (eventos de progreso y notificaciones unidireccionales).

```mermaid
graph LR
    WEB[React Web] -->|REST / WS| GW[Nginx Gateway]
    MOB[Flutter Mobile] -->|REST / WS / SSE| GW
    GW -->|/api| API[NestJS Backend]
    GW -->|/api/docs| SW[Swagger UI]
    API -->|Prisma| DB[(PostgreSQL)]
    API -->|Cache/Colas| RD[(Redis)]
    API -->|invoca| AI[Vision AI FastAPI]
    API -->|presigned| MIN[MinIO S3]
    MOB -->|streaming frames WS| AI
```

## 4. Base URL y versionado

- **Ruta base**: `https://api.angelvision.local/api/v1` (proxy Nginx: `/api` → backend NestJS).
- **Versionado por URI**: la versión mayor vive en la ruta (`/api/v1`). Cambios **incompatibles** (breaking) → `v2` con soporte transitorio de ambas. Adiciones compatibles no cambian la versión.
- **Detección de incompatibilidad**: el cliente consulta `GET /api/v1/settings/schema-version` al arrancar; si su versión mínima soportada es menor que la del servidor, la app móvil bloquea la sincronización y solicita actualización.
- **Deprecación**: los endpoints deprecados emiten el header `Warning: 299 - "Deprecated"` y Swagger los marca con `deprecated: true`.
- **Idempotencia**: los mutadores POST que crean recursos de negocio (importación, sincronización, subida de video) aceptan el header `Idempotency-Key`; ante una llave repetida se devuelve el resultado original (código `201`/`200`).

## 5. Convenciones transversales

### 5.1 Identificadores y fechas

- **IDs**: CUID generados en el **cliente** para operación offline; formato `cxxxxxxxxxxxxxxxx` (corto, ordenable). Se reciben como `id` en el body de creación.
- **Fechas**: ISO-8601 UTC (`2026-08-12T14:30:00.000Z`). El cliente envía `DateTime` en UTC; el servidor devuelve siempre UTC con `Z`.
- **Enums**: valores en **UPPER_SNAKE_CASE** idénticos a los enums Prisma (`PENDIENTE`, `EN_VALIDACION`, `PROCESANDO`, `FINALIZADA`, `SINCRONIZADA`).

### 5.2 Contrato de respuesta

- Respuestas exitosas devuelven el **recurso** directamente (nunca envueltas en `{data: ...}`), salvo listados y operaciones que incluyen metadata.
- Listado paginado:

```json
{
  "items": [],
  "page": 1,
  "limit": 20,
  "total": 145,
  "totalPages": 8,
  "hasNextPage": true
}
```

- Operación asíncrona (importación, procesamiento, subida): `202 Accepted` con `{ "operationId": "...", "status": "PROCESANDO", "location": "/api/v1/returns/imports/{id}" }`.

### 5.3 Paginación

| Método | Uso | Parámetros |
| --- | --- | --- |
| `page`/`limit` | Catálogos, usuarios, devoluciones, reportes | `?page=1&limit=20` (límite máx. 100) |
| **Cursor** (`cursor`/`limit`) | Eventos, auditoría, operaciones de sync, detecciones (recursos en crecimiento) | `?cursor=<id>&limit=50`; la respuesta incluye `nextCursor` |

### 5.4 Filtros

- Filtros por campo en **query string** con el nombre del campo: `?estado=FINALIZADA&vehiculoId=...`.
- Filtros de rango con sufijos `Desde`/`Hasta`: `?fechaDesde=2026-08-01&fechaHasta=2026-08-12`.
- Búsqueda textual con `q` (operador `ILIKE`): `?q=ref-100`.
- Filtros combinables entre sí (AND). Sin soporte de OR para mantener contratos simples.

### 5.5 Ordenamiento

- Parámetro `sort` con formato `campo:dir`, dir `asc`/`desc` (default `asc`).
- Multi-orden separado por comas: `?sort=fecha:desc,consecutivo:asc`.
- Campos de orden permitidos por recurso se documentan en Swagger (`sortableFields` en la respuesta). Ordenar por campo no permitido → `422`.

## 6. Códigos HTTP

| Código | Uso |
| --- | --- |
| `200 OK` | Lecturas, acciones completadas. |
| `201 Created` | Recurso creado (con `Location`). |
| `202 Accepted` | Operación asíncrona aceptada (importación, procesamiento, subida de video). |
| `204 No Content` | Eliminaciones, actualizaciones sin cuerpo. |
| `400 Bad Request` | Body/query inválido, multipart malformado, JSON inválido. |
| `401 Unauthorized` | Sin token, token vencido/inválido, refresh no válido. |
| `403 Forbidden` | Autenticado sin permiso para el recurso/rol. |
| `404 Not Found` | Recurso inexistente (o fuera del alcance del rol, para no filtrar). |
| `409 Conflict` | Violación de regla de negocio o concurrencia (devolución ya asignada, video ya existente, consecutivo duplicado, conflicto de sincronización). |
| `413 Payload Too Large` | Archivo excede el tamaño permitido. |
| `415 Unsupported Media Type` | Tipo MIME no soportado. |
| `422 Unprocessable Entity` | Validación de negocio/DTO, valores fuera de rango. |
| `429 Too Many Requests` | Rate limit superado. |
| `500 Internal Server Error` | Error no controlado. |
| `503 Service Unavailable` | Microservicio IA/almacenamiento indisponible, mantenimiento. |

## 7. Contrato de error estándar

Todo error (excepto los de infraestructura que puedan ocultar detalles) usa el mismo cuerpo:

```json
{
  "error": {
    "code": "RETURNS.ASSIGNED_ALREADY",
    "message": "La devolución ya está asignada a otro supervisor",
    "details": [
      { "field": "supervisorId", "message": "Solo un supervisor puede validar la devolución" }
    ],
    "requestId": "req_8x...",
    "timestamp": "2026-08-12T14:30:00.000Z"
  }
}
```

- `code`: identificador estable legible por el cliente (dominio + caso), útil para lógica de reintento y mensajería localizada.
- `details`: errores de validación por campo (class-validator).
- `requestId`: para correlación con logs y auditoría.

---

## 8. Autenticación y autorización

### 8.1 Flujo JWT

```mermaid
sequenceDiagram
    participant M as Flutter / React
    participant A as Backend NestJS
    M->>A: POST /auth/login {email, password}
    A->>A: valida credenciales, roles, estado
    A-->>M: 200 {accessToken (15 min), refreshToken, user}
    M->>M: guarda tokens y caché de permisos (Hive)
    M->>A: GET /returns (Authorization: Bearer accessToken)
    A->>A: JwtAuthGuard valida firma y expiración
    A-->>M: 200 listado
    Note over M,A: accessToken vencido
    M->>A: POST /auth/refresh {refreshToken}
    A->>A: valida en refresh_token (BD), rota token
    A-->>M: 200 {accessToken nuevo, refreshToken nuevo}
```

- **Access token** JWT: corta vida (15 min), claims `{sub, email, roles[], deviceId, jti}`. Firmado con HS256 (`JWT_SECRET`).
- **Refresh token** opaco: persistido en `refresh_token`, ligado a usuario y `Dispositivo`, con expiración (30 días) y rotación en cada uso. Revocable por logout y por cambio de contraseña.
- **Sesiones**: un dispositivo emite un `refresh_token` por login; el usuario puede tener varias sesiones activas (móvil + web).
- **Seguridad**: rate limit en login (5 intentos → 60 s de espera), bloqueo de cuenta tras 10 fallos (estado `BLOQUEADO`), y registro de `LOGIN`/`LOGOUT` en `evento` con IP y dispositivo.

### 8.2 Matriz de permisos por módulo

| Módulo | Operador ERP | Supervisor | Administrador |
| --- | --- | --- | --- |
| Auth (login/refresh/logout) | ✔ | ✔ | ✔ |
| Usuarios y Roles | — | — | ✔ |
| Catálogos (lectura) | ✔ | ✔ | ✔ |
| Catálogos (escritura) | — | — | ✔ |
| Vehículos (lectura) | ✔ | ✔ | ✔ |
| Vehículos (escritura) | — | — | ✔ |
| Devoluciones (listar/ver) | ✔ | ✔ | ✔ |
| Devoluciones (Excel/importar) | ✔ | — | ✔ |
| Devoluciones (asignar) | — | ✔ auto-asignación | ✔ |
| Validación (iniciar/finalizar) | — | ✔ (solo asignadas) | — |
| Consolidados (revisar/corregir/finalizar) | — | ✔ (solo asignadas) | ✔ (lectura) |
| Visión IA (resultados) | — | ✔ (solo su sesión) | ✔ (lectura) |
| Videos (subir/evidencia) | — | ✔ (solo su sesión) | ✔ (ver/descargar) |
| Sincronización | ✔ (dispositivo) | ✔ (dispositivo) | ✔ (dispositivo) |
| Reportes / Dashboard | — | — | ✔ |
| Auditoría | — | — | ✔ |
| Configuración | — | — | ✔ |
| Modelos IA / Entrenamiento | — | — | ✔ |

Los permisos se materializan en `permisos` + `rol_permiso` (RBAC). En NestJS: `JwtAuthGuard` (autenticación) + `RolesGuard`/`@Roles()` (rol) o `@RequirePermissions()` (permiso puntual). Regla transversal: **el supervisor solo accede a validaciones y videos de sus devoluciones asignadas**.

---

## 9. Módulos de la API

> Formato por endpoint: método HTTP, ruta, descripción, request, response, errores, permisos, validaciones, entidad afectada y caso de uso relacionado.
> Roles: `OPER`=Operador ERP, `SUP`=Supervisor, `ADMIN`=Administrador, `AUTH`=cualquier usuario autenticado.

### 9.1 Autenticación — tag `Auth`

| # | Método | Ruta | Descripción | Request | Response | Errores | Permisos | Validaciones | Entidad | Caso de uso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | POST | `/auth/login` | Autentica al usuario y abre sesión. | Body: `{email, password, device}` | `200` `{accessToken, refreshToken, user}` | `401` credenciales inválidas, `403` inactivo/bloqueado, `429` rate limit | Público | `email` formato, `password` no vacío, device opcional con `{nombre, plataforma, modelo, appVersion}` | Usuario, RefreshToken, Dispositivo, Evento | UC-01 |
| 2 | POST | `/auth/refresh` | Rota el refresh token y emite nuevo par de tokens. | Body: `{refreshToken}` | `200` `{accessToken, refreshToken}` | `401` token inválido/revocado/vencido | AUTH | `refreshToken` obligatorio | RefreshToken, Evento | UC-01 |
| 3 | POST | `/auth/logout` | Cierra la sesión del dispositivo y revoca el refresh token. | Body: `{refreshToken}` | `204` | `400` body inválido | AUTH | `refreshToken` obligatorio | RefreshToken, Evento | UC-01 |
| 4 | POST | `/auth/change-password` | Cambia la contraseña del usuario autenticado. | Body: `{currentPassword, newPassword}` | `204` | `400`/`422` validación, `401` actual incorrecta | AUTH | `newPassword` ≥ 8 caracteres, incluye letra y número; revoca demás refresh tokens | Usuario, RefreshToken, Evento | UC-01 |
| 5 | GET | `/auth/me` | Devuelve el usuario autenticado con roles y permisos. | — | `200` `{user, roles[], permissions[]}` | `401` sin sesión | AUTH | — | Usuario, UsuarioRol, RolPermiso | UC-01, UC-18 |

### 9.2 Usuarios y Roles — tag `Users`

| # | Método | Ruta | Descripción | Request | Response | Errores | Permisos | Validaciones | Entidad | Caso de uso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 6 | GET | `/users` | Lista usuarios con filtros y paginación. | Query: `estado`, `q`, `page`, `limit`, `sort` | `200` paginado de usuarios (sin `passwordHash`) | `401`, `403` | ADMIN | `estado` ∈ enum, `limit` ≤ 100 | Usuario | UC-18 |
| 7 | POST | `/users` | Crea un usuario (con rol inicial opcional). | Body: `{nombres, apellidos, correo, password, roles[]?}` | `201` usuario creado | `400`, `409` correo duplicado, `422` validación | ADMIN | `correo` único y formato email, `password` ≥ 8 con letra y número, `roles[]` existen y activos | Usuario, UsuarioRol | UC-18 |
| 8 | GET | `/users/:id` | Consulta un usuario por id. | Path: `id` | `200` usuario | `401`, `403`, `404` | ADMIN | `id` CUID válido | Usuario | UC-18 |
| 9 | PATCH | `/users/:id` | Actualiza datos del usuario. | Body: `{nombres?, apellidos?, correo?, password?}` | `200` usuario actualizado | `400`, `403`, `404`, `409` correo duplicado | ADMIN | Mismas reglas de creación sobre campos presentes | Usuario, Evento | UC-18 |
| 10 | DELETE | `/users/:id` | Desactiva (soft delete) un usuario. | Path: `id` | `204` | `403`, `404`, `409` no auto-eliminación | ADMIN | `id` no igual al autenticado | Usuario | UC-18 |
| 11 | PATCH | `/users/:id/state` | Activa, inactiva o bloquea un usuario. | Body: `{estado}` | `200` usuario con estado nuevo | `400`, `403`, `404` | ADMIN | `estado` ∈ `{ACTIVO, INACTIVO, BLOQUEADO}` | Usuario, Evento | UC-18 |
| 12 | GET | `/users/:id/roles` | Lista los roles de un usuario. | Path: `id` | `200` `[{rol, asignadoPor, createdAt}]` | `401`, `403`, `404` | ADMIN (y el propio usuario sobre sí mismo) | — | UsuarioRol | UC-18 |
| 13 | PUT | `/users/:id/roles` | Reemplaza los roles de un usuario (auditado). | Body: `{roles[]}` | `200` roles finales | `400`, `403`, `404` | ADMIN | `roles[]` no vacío y existentes; no quitar el propio ADMIN | UsuarioRol, Evento | UC-18 |
| 14 | GET | `/users/:id/permissions` | Permisos efectivos del usuario (suma de sus roles). | Path: `id` | `200` `{permissions[], roles[]}` | `401`, `403`, `404` | ADMIN o el propio usuario | — | RolPermiso | UC-18 |
| 15 | GET | `/roles` | Lista roles. | Query: `page`, `limit` | `200` paginado | `401`, `403` | ADMIN | — | Rol | UC-18 |
| 16 | POST | `/roles` | Crea un rol. | Body: `{nombre, descripcion?}` | `201` rol | `400`, `409` nombre duplicado | ADMIN | `nombre` único, kebab-case | Rol | UC-18 |
| 17 | PATCH | `/roles/:id` | Actualiza un rol. | Body: `{descripcion?}` | `200` rol | `400`, `403`, `404` | ADMIN | — | Rol | UC-18 |
| 18 | DELETE | `/roles/:id` | Elimina un rol (soft). | Path: `id` | `204` | `403`, `404`, `409` rol en uso | ADMIN | No eliminar roles asignados a usuarios | Rol | UC-18 |
| 19 | GET | `/roles/:id/permissions` | Permisos de un rol. | Path: `id` | `200` `[permiso...]` | `401`, `403`, `404` | ADMIN | — | RolPermiso | UC-18 |
| 20 | PUT | `/roles/:id/permissions` | Reemplaza permisos de un rol. | Body: `{permissionIds[]}` | `200` permisos finales | `400`, `403`, `404` | ADMIN | `permissionIds[]` existen | RolPermiso | UC-18 |
| 21 | GET | `/permissions` | Catálogo de permisos disponibles. | Query: `page`, `limit` | `200` paginado | `401`, `403` | ADMIN | — | Permiso | UC-18 |

### 9.3 Catálogos — tag `Catalog`

Los cinco recursos de catálogo (categorías, productos, referencias, presentaciones, unidades de medida) comparten el mismo contrato CRUD. Se documenta el recurso completo y las variaciones de cada uno.

| # | Método | Ruta | Descripción | Request | Response | Errores | Permisos | Validaciones | Entidad | Caso de uso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 22 | GET | `/categories` | Lista categorías. | Query: `estado`, `q`, `page`, `limit`, `sort` | `200` paginado | `401` | AUTH | — | Categoria | UC-18 |
| 23 | POST | `/categories` | Crea una categoría. | Body: `{id?, nombre, descripcion?}` | `201` | `400`, `409` nombre duplicado | ADMIN | `nombre` único y no vacío | Categoria | UC-18 |
| 24 | PATCH | `/categories/:id` | Actualiza una categoría. | Body: `{nombre?, descripcion?}` | `200` | `400`, `404`, `409` | ADMIN | — | Categoria | UC-18 |
| 25 | DELETE | `/categories/:id` | Elimina (soft) una categoría. | Path: `id` | `204` | `403`, `404`, `409` en uso | ADMIN | No eliminar si tiene productos | Categoria | UC-18 |
| 26 | GET | `/products` | Lista productos. | Query: `categoriaId`, `estado`, `q`, `page`, `limit`, `sort` | `200` paginado con `categoria` embebida | `401` | AUTH | — | Producto | UC-18 |
| 27 | POST | `/products` | Crea un producto. | Body: `{id?, categoriaId, nombre, descripcion?}` | `201` | `400`, `404` categoría, `422` | ADMIN | `categoriaId` existe, `nombre` no vacío | Producto | UC-18 |
| 28 | PATCH | `/products/:id` | Actualiza un producto. | Body: `{categoriaId?, nombre?, descripcion?}` | `200` | `400`, `404`, `422` | ADMIN | — | Producto | UC-18 |
| 29 | DELETE | `/products/:id` | Elimina (soft) un producto. | Path: `id` | `204` | `403`, `404`, `409` en uso | ADMIN | No eliminar si tiene referencias | Producto | UC-18 |
| 30 | GET | `/references` | Lista referencias (entidad central). | Query: `productoId`, `codigo`, `estado`, `q`, `page`, `limit`, `sort` | `200` paginado con producto/presentación/unidad | `401` | AUTH | — | Referencia | UC-18, UC-04 |
| 31 | POST | `/references` | Crea una referencia. | Body: `{id?, productoId, codigo, descripcion?, presentacionId, cantidadContenido?, unidadId}` | `201` | `400`, `404`, `409` código duplicado, `422` | ADMIN | `codigo` único, FKs existentes, `cantidadContenido` ≥ 0 | Referencia | UC-18 |
| 32 | PATCH | `/references/:id` | Actualiza una referencia. | Body: campos parciales | `200` | `400`, `404`, `409`, `422` | ADMIN | Iguales a creación | Referencia | UC-18 |
| 33 | DELETE | `/references/:id` | Elimina (soft) una referencia. | Path: `id` | `204` | `403`, `404`, `409` en uso | ADMIN | No eliminar si está en devoluciones | Referencia | UC-18 |
| 34 | GET | `/presentations` | Lista presentaciones. | Query: `estado`, `page`, `limit` | `200` paginado | `401` | AUTH | — | Presentacion | UC-18 |
| 35 | POST | `/presentations` | Crea una presentación. | Body: `{id?, nombre, descripcion?}` | `201` | `400`, `409` | ADMIN | `nombre` único | Presentacion | UC-18 |
| 36 | PATCH | `/presentations/:id` | Actualiza presentación. | Body: `{nombre?, descripcion?}` | `200` | `400`, `404`, `409` | ADMIN | — | Presentacion | UC-18 |
| 37 | DELETE | `/presentations/:id` | Elimina (soft) presentación. | Path: `id` | `204` | `403`, `404`, `409` | ADMIN | No eliminar si está en uso | Presentacion | UC-18 |
| 38 | GET | `/units` | Lista unidades de medida. | Query: `estado`, `page`, `limit` | `200` paginado | `401` | AUTH | — | UnidadMedida | UC-18 |
| 39 | POST | `/units` | Crea unidad de medida. | Body: `{id?, nombre, abreviatura?}` | `201` | `400`, `409` | ADMIN | `nombre` único | UnidadMedida | UC-18 |
| 40 | PATCH | `/units/:id` | Actualiza unidad. | Body: `{nombre?, abreviatura?}` | `200` | `400`, `404`, `409` | ADMIN | — | UnidadMedida | UC-18 |
| 41 | DELETE | `/units/:id` | Elimina (soft) unidad. | Path: `id` | `204` | `403`, `404`, `409` | ADMIN | No eliminar si está en uso | UnidadMedida | UC-18 |

**Lectura offline de catálogos**: los GET de catálogos soportan `?sync=true` + `cursor`, que devuelve además `schemaVersion` y solo registros con `updatedAt > cursor`, para la descarga incremental del móvil (ver §13.1).

### 9.4 Vehículos — tag `Vehicles`

| # | Método | Ruta | Descripción | Request | Response | Errores | Permisos | Validaciones | Entidad | Caso de uso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 42 | GET | `/vehicles` | Lista vehículos. | Query: `estado`, `q`, `page`, `limit`, `sort` | `200` paginado | `401` | AUTH | `q` busca por placa | Vehiculo | UC-18, UC-04 |
| 43 | POST | `/vehicles` | Crea un vehículo por placa. | Body: `{id?, placa}` | `201` | `400`, `409` placa duplicada | ADMIN | `placa` única, formato `AAA-000`/`AAA000` | Vehiculo | UC-18 |
| 44 | GET | `/vehicles/:id` | Consulta un vehículo y sus devoluciones. | Path: `id` | `200` `{vehiculo, devoluciones[]}` | `401`, `404` | AUTH | — | Vehiculo, Devolucion | UC-04 |
| 45 | PATCH | `/vehicles/:id` | Actualiza un vehículo. | Body: `{placa?, estado?}` | `200` | `400`, `404`, `409` | ADMIN | `estado` ∈ `{ACTIVO, INACTIVO}` | Vehiculo | UC-18 |
| 46 | DELETE | `/vehicles/:id` | Elimina (soft) un vehículo. | Path: `id` | `204` | `403`, `404`, `409` con devoluciones | ADMIN | No eliminar si tiene devoluciones | Vehiculo | UC-18 |

### 9.5 Devoluciones e Importación — tag `Returns`

> Equivalencia terminológica: "Factura" del negocio = entidad `devolucion`; "línea de factura" = `detalle_devolucion`.

| # | Método | Ruta | Descripción | Request | Response | Errores | Permisos | Validaciones | Entidad | Caso de uso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 47 | GET | `/returns` | Lista devoluciones con filtros y paginación. | Query: `estado`, `vehiculoId`, `supervisorId`, `fechaDesde`, `fechaHasta`, `asignadasAMi=true`, `q`, `page`, `limit`, `sort` | `200` paginado (con `validacion.estado` y placa) | `401` | AUTH | `estado` ∈ enum EstadoDevolucion, fechas coherentes (desde ≤ hasta) | Devolucion, Validacion | UC-04 |
| 48 | GET | `/returns/:id` | Consulta una devolución con su resumen. | Path: `id` | `200` `{devolucion, vehiculo, validacion?, resumen}` | `401`, `404` | AUTH (SUP solo asignadas) | — | Devolucion | UC-04 |
| 49 | GET | `/returns/:id/lines` | Líneas esperadas de la devolución. | Path: `id`; Query: `page`, `limit` | `200` paginado de `detalle_devolucion` | `401`, `404` | AUTH (SUP solo asignadas) | — | DetalleDevolucion | UC-10 |
| 50 | POST | `/returns/:id/assign` | Asigna la devolución a un supervisor (o auto-asignación). | Body: `{supervisorId?}` | `200` `{validacion}` estado `PENDIENTE` | `400`, `401`, `403`, `404`, `409` ya asignada | SUP (auto), ADMIN | `supervisorId` existe y está `ACTIVO`; solo una `validacion` activa por devolución | Validacion, Evento | UC-05 |
| 51 | POST | `/returns/excel/upload` | Sube el Excel del ERP (multipart). | `multipart/form-data`: `file`, `fileName?`; header `Idempotency-Key` | `202` `{operationId, status, location}` | `400`, `413`, `415`, `422` estructura | OPER, ADMIN | Extensión `.xlsx`/`.xls`, MIME de Excel, tamaño ≤ 10 MB, plantilla con columnas obligatorias | Devolucion (temporal), Evento | UC-02 |
| 52 | POST | `/returns/excel/import` | Confirma la importación del Excel cargado y crea la devolución. | Body: `{uploadId}` | `202` `{operationId, status}` (crea devolución `PENDIENTE`) | `400`, `404` upload inexistente, `409` consecutivo duplicado | OPER, ADMIN | `uploadId` válido; el archivo ya está validado | Devolucion, DetalleDevolucion, Evento | UC-03 |
| 53 | GET | `/returns/imports` | Lista operaciones de importación. | Query: `estado`, `fechaDesde`, `fechaHasta`, `page`, `limit`, `sort` | `200` paginado | `401`, `403` | OPER, ADMIN | — | Evento, Devolucion | UC-03 |
| 54 | GET | `/returns/imports/:id` | Estado y resultado de la importación. | Path: `id` | `200` `{operationId, estado, resumen: {filas, ok, errores[]}, devolucionId?}` | `401`, `403`, `404` | OPER, ADMIN | — | Devolucion, Evento | UC-03 |

Reglas de importación: el Excel es **temporal** (no queda como fuente persistente), una devolución proviene **exclusivamente** del ERP, `consecutivo` único (duplicado → `409`), referencias desconocidas se registran como alertas sin bloquear la importación.

### 9.6 Validación — tag `Validation`

| # | Método | Ruta | Descripción | Request | Response | Errores | Permisos | Validaciones | Entidad | Caso de uso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 55 | POST | `/returns/:id/validation/start` | Inicia la validación y crea la sesión. | Body: `{deviceId}` | `200` `{validacion, sesion}` estado `EN_VALIDACION` | `400`, `401`, `403` no asignado, `404`, `409` ya en curso | SUP (asignado) | Solo el supervisor asignado; devolución `PENDIENTE`; dispositivo registrado | Validacion, SesionValidacion, Evento | UC-06 |
| 56 | POST | `/returns/:id/validation/finish` | Finaliza la validación con decisión del supervisor. | Body: `{consolidadoId}` | `200` `{validacion}` estado `FINALIZADA` | `400`, `401`, `403`, `404`, `409` sin video o consolidado sin revisar | SUP (asignado) | Requiere video oficial guardado y consolidado revisado | Validacion, Consolidado, Evento | UC-14 |
| 57 | GET | `/returns/:id/validation` | Estado actual de la validación de una devolución. | Path: `id` | `200` `{validacion, sesion, video?, consolidado?}` | `401`, `403`, `404` | AUTH (SUP solo asignadas) | — | Validacion | UC-04, UC-14 |
| 58 | GET | `/validations` | Lista validaciones (filtros). | Query: `estado`, `supervisorId`, `vehiculoId`, `fechaDesde`, `fechaHasta`, `page`, `limit`, `sort` | `200` paginado | `401` | AUTH | `estado` ∈ enum EstadoValidacion | Validacion | UC-04 |
| 59 | GET | `/validations/:id` | Consulta una validación completa. | Path: `id` | `200` `{validacion, devolucion, sesiones[], consolidado}` | `401`, `403`, `404` | AUTH (SUP solo asignadas) | — | Validacion | UC-14 |
| 60 | GET | `/validations/:id/sessions` | Sesiones de la validación. | Path: `id` | `200` `[sesion...]` con `video` | `401`, `403`, `404` | AUTH (SUP solo asignadas) | — | SesionValidacion | UC-06, UC-07 |

### 9.7 Consolidados — tag `Consolidated`

| # | Método | Ruta | Descripción | Request | Response | Errores | Permisos | Validaciones | Entidad | Caso de uso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 61 | GET | `/validations/:id/consolidado` | Consulta el consolidado (temporal o final). | Path: `id` | `200` `{consolidado, lineas[]}` con esperado/detectado/aprobado | `401`, `403`, `404` | AUTH (SUP solo asignadas) | — | Consolidado, DetalleConsolidado | UC-13 |
| 62 | POST | `/validations/:id/consolidado` | Genera la propuesta de consolidado a partir del **resultado temporal** de la IA (sugerencia). | Body: `{observacion?}` | `201` consolidado `TEMPORAL` | `400`, `401`, `403`, `404`, `409` ya existe final | SUP (asignado) | Requiere `resultado_ia` de la sesión; no sobreescribe un consolidado `FINAL` | Consolidado, DetalleConsolidado | UC-13 |
| 63 | PATCH | `/consolidado/lines/:lineId` | Corrección manual del supervisor (cantidades). | Body: `{aprobadoPacas?, aprobadoUnidades?, motivo}` | `200` línea actualizada | `400`, `401`, `403`, `404`, `409` consolidado final | SUP (asignado) | Cantidades ≥ 0, `motivo` obligatorio; registra `historial_correcion` con original/modificado | DetalleConsolidado, HistorialCorreccion, Evento | UC-12 |
| 64 | GET | `/consolidado/lines/:lineId/corrections` | Historial de correcciones de una línea. | Path: `lineId`; Query: `page`, `limit`, `sort` | `200` paginado | `401`, `403`, `404` | AUTH (SUP asignado, ADMIN) | — | HistorialCorreccion | UC-12, UC-21 |
| 65 | POST | `/consolidado/:id/finalize` | Marca el consolidado como definitivo (decisión final). | Body: `{}` | `200` consolidado `FINAL` con `version` y `finalizadoPor` | `400`, `401`, `403`, `404`, `409` ya final | SUP (asignado) | Solo `TEMPORAL` → `FINAL`; verifica que el supervisor sea el asignado | Consolidado, Evento | UC-13, UC-14 |

Regla transversal: **la IA propone, el supervisor decide**. La API separa el **resultado temporal** de la IA (sugerencia, §9.8) del **consolidado final** aprobado (`/consolidado/:id/finalize`); el consolidado `TEMPORAL` conserva los valores sugeridos y las correcciones provisionales hasta el cierre. Toda modificación de cantidades queda auditada en `historial_correcion` (usuario, motivo, original → modificado por pacas/unidades).

### 9.8 Visión IA — tag `Vision`

| # | Método | Ruta | Descripción | Request | Response | Errores | Permisos | Validaciones | Entidad | Caso de uso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 66 | GET | `/vision/sessions/:id/result` | Resultado global IA de la sesión. | Path: `id` | `200` `{resultado, modelo, confianzaGeneral, precisionGeneral}` | `401`, `403`, `404`, `503` IA no disponible | SUP (su sesión), ADMIN | — | ResultadoIA, ModeloIA | UC-08 |
| 67 | GET | `/vision/sessions/:id/detections` | Detecciones de la sesión. | Path: `id`; Query: `tipoDeteccion`, `estado`, `zonaId`, `page`, `limit`, `cursor` | `200` paginado por cursor | `401`, `403`, `404` | SUP (su sesión), ADMIN | — | ProductoDetectado | UC-09 |
| 68 | PATCH | `/vision/detections/:id` | Confirma o rechaza una detección (decisión del supervisor). | Body: `{estado, observacion?}` | `200` detección | `400`, `401`, `403`, `404`, `409` sesión finalizada | SUP (su sesión) | `estado` ∈ `{CONFIRMADO, RECHAZADO}`; solo si la sesión está activa | ProductoDetectado, Evento | UC-09, UC-12 |
| 69 | GET | `/vision/sessions/:id/comparison` | Comparación factura vs detectado. | Path: `id` | `200` `{lineas[]}` con esperado/detectado/diferencia/estado (coincide, faltante, sobrante, no esperado) | `401`, `403`, `404`, `503` | SUP (su sesión), ADMIN | — | DetalleDevolucion, ProductoDetectado | UC-10 |
| 70 | GET | `/vision/sessions/:id/unregistered` | Productos no registrados detectados. | Path: `id`; Query: `page`, `limit` | `200` paginado | `401`, `403`, `404` | SUP (su sesión), ADMIN | — | ProductoNoRegistrado | UC-11 |
| 71 | POST | `/vision/sessions/:id/unregistered/:unregisteredId/confirm` | Confirma y agrega un producto no registrado al consolidado. | Body: `{referenciaId?, cantidadAprobadaPacas?, motivo}` | `200` línea de consolidado creada | `400`, `401`, `403`, `404`, `409` consolidado final | SUP (su sesión) | `motivo` obligatorio; consolidado en `TEMPORAL`; audita la adición | ProductoNoRegistrado, DetalleConsolidado, HistorialCorreccion, Evento | UC-11 |
| 72 | POST | `/vision/sessions/:id/video/start` | Inicia un **intento temporal de grabación** de la sesión (reemplaza cualquier intento pendiente anterior). | Body: `{fps?, resolucion?}` | `200` `{sesion, intentoId}` | `400`, `401`, `403`, `404`, `409` video oficial ya existe | SUP (su sesión) | Una sola sesión activa; permite varios intentos temporales reemplazables; solo **un video oficial** por sesión al finalizar (`@@unique([sesionId])`); `409` si el video oficial ya se consolidó | SesionValidacion, Video | UC-07 |
| 73 | POST | `/vision/sessions/:id/video/stop` | Detiene el intento temporal actual; se conserva como **intento reemplazable** hasta el cierre de la sesión, cuando queda el video oficial. | Body: `{intentoId, duracionSegundos, peso, metadata?}` | `200` `{intento}` | `400`, `401`, `403`, `404` | SUP (su sesión) | `duracionSegundos` ≥ 0; los intentos descartados no se suben ni se persisten | SesionValidacion, Video | UC-07 |

**Inyección de resultados de la IA (servicio a servicio)**: el microservicio Vision AI publica detecciones y el resultado global mediante un contrato interno protegido con `X-API-Key`, sobre el mismo recurso de sesión (WebSocket interno + persistencia vía backend NestJS). Estos endpoints **no modifican** el consolidado; solo registran sugerencias (estado `PENDIENTE`). **Ningún endpoint de la API permite que la IA tome una decisión**: aprobar/rechazar detecciones, corregir cantidades, agregar no registrados o finalizar el consolidado son acciones exclusivas del supervisor.

### 9.9 Videos — tag `Videos`

| # | Método | Ruta | Descripción | Request | Response | Errores | Permisos | Validaciones | Entidad | Caso de uso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 74 | POST | `/videos/upload/initiate` | Inicia subida resumible por chunks. | Body: `{sesionId, fileName, mimeType, size, totalChunks}` | `201` `{videoId, uploadId, presignedUrls[]}` | `400`, `401`, `403`, `404`, `413` | SUP (su sesión) | `mimeType` video/*, `size` ≤ 4 GB, ≤ 5000 chunks de máx. 10 MB | Video | UC-07 |
| 75 | PUT | `/videos/:videoId/chunks/:index` | Sube un chunk (firma pre-firmada de MinIO). | Path: `videoId`, `index`; body binario | `200` `{uploaded: index}` | `400`, `401`, `404`, `409` orden incorrecto | SUP (su sesión) | Índice consecutivo esperado; tamaño de chunk dentro del máximo | Video | UC-07 |
| 76 | POST | `/videos/:videoId/upload/complete` | Completa la subida y consolida el video. | Body: `{etags[]}` | `200` `{video}` con `ruta`, `duracionSegundos` | `400`, `401`, `403`, `404`, `409` incompleto | SUP (su sesión) | Todos los chunks subidos; verifica checksums | Video | UC-07 |
| 77 | GET | `/videos/:videoId` | Metadatos del video. | Path: `videoId` | `200` `{video}` | `401`, `403`, `404` | AUTH (SUP de su sesión, ADMIN) | — | Video | UC-07 |
| 78 | GET | `/videos/:videoId/stream` | Streaming del video de evidencia (HTTP Range). | Path: `videoId`; Header `Range` | `206 Partial Content` (HLS/MP4) | `400`, `401`, `403`, `404`, `416` rango inválido | AUTH (SUP de su sesión, ADMIN) | Soporta `Range` bytes | Video | UC-07, UC-21 |
| 79 | GET | `/videos/:videoId/download` | Descarga el video de evidencia. | Path: `videoId` | `200` binario | `401`, `403`, `404` | ADMIN | — | Video | UC-07, UC-21 |

### 9.10 Sincronización Offline — tag `Sync`

| # | Método | Ruta | Descripción | Request | Response | Errores | Permisos | Validaciones | Entidad | Caso de uso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 80 | POST | `/sync/pull` | Descarga incremental de datos del servidor. | Body: `{deviceId, lastSyncAt, schemaVersion, resources[]}` | `200` `{schemaVersion, data:{resource:[...]}, tombstones[], serverTime, nextCursor}` | `400`, `401`, `409` schema incompatible, `422` | AUTH (dispositivo) | `schemaVersion` ≥ mínima soportada; `resources` ∈ `{catalogos, devoluciones, validaciones, consolidados}` | Multi (catálogos, devoluciones, etc.) | UC-15 |
| 81 | POST | `/sync/push` | Envía operaciones locales pendientes. | Body: `{deviceId, operations[]}` con `{id, entidad, operacion, registroId, payload, clienteUpdatedAt}` | `200` `{results[]}` con `{operationId, estado, aplicado?|conflicto?, conflictId?}` | `400`, `401`, `409`, `422` | AUTH (dispositivo) | `operacion` ∈ `{CREAR, ACTUALIZAR, ELIMINAR}`; payload válido por entidad; lote máx. 200 | Sincronizacion, Evento | UC-15 |
| 82 | GET | `/sync/status` | Estado de la cola de sincronización del dispositivo. | Query: `deviceId` | `200` `{pendientes, enviados, conflictos, fallidos, ultimaSync}` | `401` | AUTH (dispositivo) | — | Sincronizacion | UC-15 |
| 83 | POST | `/sync/conflicts/:conflictId/resolve` | Resolución de conflicto con confirmación del supervisor. | Body: `{resolucion: "SERVIDOR"|"CLIENTE", motivo}` | `200` `{aplicado}` | `400`, `401`, `403`, `404`, `409` | SUP (cuando el conflicto es de cantidades), ADMIN | `motivo` obligatorio en conflictos de cantidades; nunca resolución silenciosa | Sincronizacion, DetalleConsolidado, HistorialCorreccion, Evento | UC-15 |

Política de conflictos: **último valor con `updatedAt`** para datos generales; en **cantidades del consolidado** el conflicto queda en estado `CONFLICTO` y exige la decisión del supervisor vía §9.7 (nunca se resuelve automáticamente).

### 9.11 Reportes y Dashboard — tag `Reports`

| # | Método | Ruta | Descripción | Request | Response | Errores | Permisos | Validaciones | Entidad | Caso de uso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 84 | GET | `/reports/validations` | Reporte de validaciones. | Query: `fechaDesde`, `fechaHasta`, `vehiculoId`, `supervisorId`, `estado`, `page`, `limit`, `sort`, `export=csv\|pdf` | `200` paginado o binario exportado | `401`, `403` | ADMIN | Fechas coherentes | Validacion, Devolucion | UC-16 |
| 85 | GET | `/reports/corrections` | Reporte de correcciones. | Query: `fechaDesde`, `fechaHasta`, `supervisorId`, `motivo`, `page`, `limit` | `200` paginado | `401`, `403` | ADMIN | — | HistorialCorreccion | UC-16 |
| 86 | GET | `/reports/reconciliation` | Conciliación esperado vs detectado vs aprobado. | Query: `fechaDesde`, `fechaHasta`, `vehiculoId`, `page`, `limit` | `200` paginado con diferencias por referencia | `401`, `403` | ADMIN | — | DetalleConsolidado, DetalleDevolucion | UC-16 |
| 87 | GET | `/reports/dashboard/summary` | Métricas del dashboard. | Query: `fechaDesde`, `fechaHasta` | `200` `{totales, porEstado, porVehiculo, porSupervisor, desviacionesIA}` | `401`, `403` | ADMIN | Fechas coherentes | Devolucion, Validacion, ResultadoIA | UC-17 |
| 88 | GET | `/reports/dashboard/timeline` | Serie temporal de validaciones. | Query: `fechaDesde`, `fechaHasta`, `granularidad=dia\|semana\|mes` | `200` serie | `401`, `403` | ADMIN | `granularidad` ∈ enum | Devolucion, Validacion | UC-17 |

### 9.12 Auditoría — tag `Audit`

| # | Método | Ruta | Descripción | Request | Response | Errores | Permisos | Validaciones | Entidad | Caso de uso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 89 | GET | `/audit/events` | Eventos de dominio (bitácora). | Query: `tipo`, `usuarioId`, `dispositivoId`, `fechaDesde`, `fechaHasta`, `page`, `limit`, `cursor`, `sort` | `200` paginado por cursor | `401`, `403` | ADMIN | `tipo` ∈ enum TipoEvento | Evento | UC-21 |
| 90 | GET | `/audit/events/:id` | Detalle de un evento. | Path: `id` | `200` `{evento}` con `metadata` | `401`, `403`, `404` | ADMIN | — | Evento | UC-21 |
| 91 | GET | `/audit/corrections` | Historial global de correcciones. | Query: `usuarioId`, `fechaDesde`, `fechaHasta`, `page`, `limit`, `sort` | `200` paginado | `401`, `403` | ADMIN | — | HistorialCorreccion | UC-12, UC-21 |

### 9.13 Configuración — tag `Settings`

| # | Método | Ruta | Descripción | Request | Response | Errores | Permisos | Validaciones | Entidad | Caso de uso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 92 | GET | `/settings` | Parámetros de configuración del sistema. | Query: `page`, `limit` | `200` `{clave, valor, descripcion}` | `401`, `403` | ADMIN | — | Configuracion | UC-19 |
| 93 | PUT | `/settings/:key` | Actualiza un parámetro (auditado). | Body: `{valor}` | `200` actualizado | `400`, `401`, `403`, `404` | ADMIN | `valor` no vacío; claves protegidas requieren doble confirmación | Configuracion, Evento | UC-19 |
| 94 | GET | `/settings/schema-version` | Versión de esquema mínima compatible (público para clientes). | — | `200` `{schemaVersion, minClientVersion, deprecations[]}` | — | Público | — | Configuracion | UC-19, UC-15 |

### 9.14 Modelos IA y Entrenamiento — tag `Models`

| # | Método | Ruta | Descripción | Request | Response | Errores | Permisos | Validaciones | Entidad | Caso de uso |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 95 | GET | `/models` | Lista modelos IA. | Query: `estado`, `page`, `limit`, `sort` | `200` paginado | `401`, `403` | ADMIN | `estado` ∈ enum EstadoModeloIA | ModeloIA | UC-20 |
| 96 | POST | `/models` | Registra un modelo IA. | Body: `{id?, nombre, version, precision?, fechaEntrenamiento?}` | `201` | `400`, `403`, `409` nombre+versión duplicado | ADMIN | Unicidad `(nombre, version)` | ModeloIA | UC-20 |
| 97 | PATCH | `/models/:id` | Actualiza un modelo (estado, precisión). | Body: `{estado?, precision?}` | `200` | `400`, `403`, `404` | ADMIN | `estado` ∈ enum | ModeloIA | UC-20 |
| 98 | DELETE | `/models/:id` | Archiva (soft delete) un modelo. | Path: `id` | `204` | `403`, `404`, `409` activo en uso | ADMIN | No eliminar modelo `ACTIVO` en producción | ModeloIA | UC-20 |
| 99 | POST | `/models/:id/trainings` | Crea un entrenamiento. | Body: `{id?, cantidadImagenes, observacion?}` | `201` | `400`, `403`, `404` | ADMIN | `cantidadImagenes` ≥ 0 | Entrenamiento | UC-20 |
| 100 | GET | `/models/:id/trainings` | Lista entrenamientos de un modelo. | Path: `id`; Query: `page`, `limit`, `sort` | `200` paginado | `401`, `403`, `404` | ADMIN | — | Entrenamiento | UC-20 |
| 101 | POST | `/trainings/:id/images` | Sube imágenes etiquetadas para entrenamiento. | `multipart/form-data`: `images[]` (jpg/png), `etiquetas[]` | `202` `{operationId, status}` | `400`, `403`, `404`, `413`, `415` | ADMIN | Imagen ≤ 5 MB, MIME jpg/png/webp | ImagenEntrenamiento | UC-20 |
| 102 | GET | `/trainings/:id/images` | Lista imágenes de un entrenamiento. | Path: `id`; Query: `page`, `limit`, `cursor` | `200` paginado | `401`, `403`, `404` | ADMIN | — | ImagenEntrenamiento | UC-20 |

---

## 10. Carga de archivos

### 10.1 Subida de Excel (ERP)

- **Transporte**: `multipart/form-data` en `POST /returns/excel/upload` (endpoint §51).
- **Validación**: extensión y MIME (`.xlsx`/`.xls`, `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`), tamaño ≤ 10 MB (`413` si excede), plantilla con columnas obligatorias (consecutivo, placa, referencia, cantidad de pacas, fecha).
- **Procesamiento asíncrono**: el servidor devuelve `202` con `operationId`; el resultado se consulta en `GET /returns/imports/:id` (§54). El progreso se notifica por **SSE** (`importacion-progreso`, §14).
- **Seguridad**: el archivo se valida con parser estricto (SheetJS) y **nunca** se ejecuta contenido; se descarta tras la importación (es temporal).

### 10.2 Subida de Video (evidencia)

- **Modelo**: subida **por chunks resumible** sobre MinIO/S3 (firmas pre-firmadas). **Solo se sube el video oficial** (al cierre de la sesión); los intentos temporales de grabación permanecen como artefactos locales del dispositivo y se reemplazan sin subirse ni persistirse.
  1. `POST /videos/upload/initiate` (§74) → `videoId`, `uploadId`, `presignedUrls[]`.
  2. `PUT /videos/:videoId/chunks/:index` (§75) contra el URL pre-firmado; el cliente registra el `etag` de cada parte.
  3. `POST /videos/:videoId/upload/complete` (§76) con los `etags` para consolidar el objeto.
- **Límites**: archivo ≤ 4 GB, chunks ≤ 10 MB, total ≤ 5000 chunks (`413` en exceso).
- **Reanudación**: el estado de la subida se consulta con `GET /videos/:videoId` (partes ya subidas); un upload huérfano expira en 24 h.
- **Evidencia**: al completarse se persiste el registro `video` con `ruta`, `duracionSegundos`, `fps`, `resolucion`, `peso`; un único video oficial por sesión (`@@unique([sesionId])`, `409` si ya existe). Si la calidad del recorrido es insuficiente, el supervisor repite con un nuevo intento temporal y el anterior se descarta.

## 11. Streaming de cámara

La cámara del móvil transmite frames al backend durante la validación, mientras el microservicio IA los analiza en tiempo real.

### 11.1 Canal WebSocket

- **Endpoint**: `wss://api.angelvision.local/api/v1/vision/sessions/:id/stream` (autenticado con `?token=<accessToken>`).
- **Protocolo de mensajes** (JSON, comprimido; frames JPEG):

```json
// móvil → servidor
{ "type": "frame", "sequence": 1, "timestamp": "...", "jpeg": "<base64>", "calidad": "alta" }
{ "type": "control", "action": "start" | "stop" | "pausa" | "reanudar", "zona": 1 }

// servidor → móvil (guía IA)
{ "type": "guia", "zona": 1, "mensaje": "Recorra el costado izquierdo", "color": "verde" }
{ "type": "deteccion", "id": "...", "referencia": "...", "tipo": "PACA"|"UNIDAD", "confianza": 0.93, "bbox": {...} }
{ "type": "calidad", "fps": 24, "perdidaFrames": 3 }
{ "type": "estado", "estado": "PROCESANDO" | "FINALIZADA" }
```

- **Flujo**: el móvil abre el WS al iniciar la sesión (§55), envía frames mientras recorre el vehículo; el backend reenvía al microservicio IA por WS interno y retorna la guía en tiempo real. Al `stop` (§73) se cierra el WS y se dispara la consolidación de `resultado_ia`.
- **Control de calidad**: si la pérdida de frames supera un umbral configurable, el backend emite `calidad` con alerta y el móvil sugiere repetir el recorrido de la zona; la repetición se realiza como un nuevo intento temporal de grabación que reemplaza el anterior (solo el video oficial se conserva).
- **Offline**: sin conectividad, los frames se procesan on-device (móvil) y el resultado se sincroniza al recuperar Internet (§13).

## 12. WebSockets necesarios

| Canal | Autenticación | Dirección | Propósito |
| --- | --- | --- | --- |
| `/api/v1/vision/sessions/:id/stream` | Bearer token (móvil) | Bidireccional | Streaming de cámara y guía IA (§11) |
| `/api/v1/notifications` | Bearer token | Servidor → cliente | Notificaciones de asignación, validación finalizada, conflictos de sincronización y alertas de IA |

## 13. Sincronización offline (Flutter)

Flujo general:

```mermaid
sequenceDiagram
    participant F as App Flutter (offline)
    participant B as Backend
    Note over F: genera IDs CUID y timestamps locales (Hive)
    F->>F: opera sin conexión (validación, video, correcciones)
    F->>B: POST /sync/push (operaciones locales + updatedAt)
    B->>B: aplica con LWW; detecta conflictos de cantidades
    B-->>F: 200 results[] {aplicado | conflicto}
    alt hay conflictos
        F->>F: muestra confirmación al Supervisor
        F->>B: POST /sync/conflicts/:id/resolve
    end
    F->>B: POST /sync/pull (lastSyncAt, schemaVersion)
    B-->>F: 200 datos incrementales + tombstones + serverTime
    F->>F: aplica y actualiza caché local
```

- **IDs offline**: el móvil genera CUID y timestamps locales; el servidor acepta el `id` del cliente en los mutadores (nunca autoincrementales).
- **Pull incremental** (§80): solo registros con `updatedAt > lastSyncAt`, más `tombstones` para propagar borrados (soft delete).
- **Push con cola** (§81): las operaciones pendientes viajan en `Sincronizacion` local; el servidor aplica **LWW por `updatedAt`** y responde por operación.
- **Conflictos**: cantidades del consolidado → `CONFLICTO` y confirmación del supervisor (§83). Nunca resolución automática silenciosa.
- **No sobrescritura de la decisión humana**: la sincronización **nunca sobrescribe la decisión final del supervisor**; las cantidades del consolidado final solo cambian por corrección auditada del supervisor (§63) y cualquier conflicto queda trazado (§83).
- **Versionado de esquema**: `GET /settings/schema-version` (§94); si es incompatible, la app bloquea la sincronización.

## 14. Eventos SSE (Server-Sent Events)

SSE se usa para notificaciones **unidireccionales** de progreso y eventos. Endpoint: `GET /api/v1/events/stream` (Bearer token; re-intento con `Last-Event-ID`).

| Evento (`event:`) | Datos (`data:`) | Destinatarios | Uso |
| --- | --- | --- | --- |
| `importacion-progreso` | `{operationId, progreso, filasOk, errores[]}` | OPER (origen) | Progreso de importación de Excel (UC-02/03) |
| `sincronizacion-progreso` | `{deviceId, pendientes, aplicados, conflictos}` | dispositivo | Progreso de sync (UC-15) |
| `ia-estado` | `{sesionId, estado, confianzaGeneral}` | SUP (sesión) | Estado del procesamiento IA (UC-08) |
| `validacion-eventos` | `{validacionId, evento}` | ADMIN / SUP | Eventos de dominio (UC-14, UC-21) |
| `conflicto-nuevo` | `{conflictoId, resumen}` | SUP | Aviso de conflicto de sincronización (UC-15) |
| `notificacion` | `{tipo, titulo, mensaje, recurso}` | rol destino | Asignaciones y alertas (UC-05) |

## 15. Swagger Tags y agrupación por módulos

| Swagger Tag | Módulo NestJS | Recurso base |
| --- | --- | --- |
| `Auth` | `AuthModule` | `/auth` |
| `Users` | `UsersModule` | `/users`, `/roles`, `/permissions` |
| `Catalog` | `CatalogModule` | `/categories`, `/products`, `/references`, `/presentations`, `/units` |
| `Vehicles` | `CatalogModule` | `/vehicles` |
| `Returns` | `ReturnsModule` | `/returns`, `/returns/excel`, `/returns/imports` |
| `Validation` | `ValidationModule` | `/returns/:id/validation`, `/validations` |
| `Consolidated` | `ValidationModule` | `/consolidado` |
| `Vision` | `VisionModule` | `/vision` |
| `Videos` | `VisionModule` | `/videos` |
| `Sync` | `SyncModule` | `/sync` |
| `Reports` | `ReportsModule` | `/reports` |
| `Audit` | `AuditModule` | `/audit` |
| `Settings` | `SettingsModule` | `/settings` |
| `Models` | `VisionModule` | `/models`, `/trainings` |

Regla de Swagger: cada controlador declara `@ApiTags('<tag>')`, cada DTO sus esquemas (`@ApiProperty`) y cada operación sus códigos de respuesta (`@ApiResponse`). El documento OpenAPI 3 resultante es el **contrato oficial** para generar clientes Flutter (openapi_generator) y React (openapi-typescript).

## 16. Estructura completa de la API por módulos

| Módulo | Métodos | Rutas |
| --- | --- | --- |
| **Auth** | POST POST POST POST GET | `/auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/change-password`, `/auth/me` |
| **Usuarios y Roles** | GET POST GET PATCH DELETE PATCH GET PUT GET / GET POST PATCH DELETE GET PUT GET | `/users`, `/users/:id`, `/users/:id/state`, `/users/:id/roles`, `/users/:id/permissions`, `/roles`, `/roles/:id`, `/roles/:id/permissions`, `/permissions` |
| **Catálogos** | CRUD ×5 | `/categories`, `/products`, `/references`, `/presentations`, `/units` |
| **Vehículos** | GET POST GET PATCH DELETE | `/vehicles`, `/vehicles/:id` |
| **Devoluciones** | GET GET GET POST POST POST GET GET | `/returns`, `/returns/:id`, `/returns/:id/lines`, `/returns/:id/assign`, `/returns/excel/upload`, `/returns/excel/import`, `/returns/imports`, `/returns/imports/:id` |
| **Validación** | POST POST GET GET GET GET | `/returns/:id/validation/start`, `/returns/:id/validation/finish`, `/returns/:id/validation`, `/validations`, `/validations/:id`, `/validations/:id/sessions` |
| **Consolidados** | GET POST PATCH GET POST | `/validations/:id/consolidado`, `/consolidado/lines/:lineId`, `/consolidado/lines/:lineId/corrections`, `/consolidado/:id/finalize` |
| **Visión IA** | GET GET PATCH GET GET POST POST POST | `/vision/sessions/:id/result`, `/vision/sessions/:id/detections`, `/vision/detections/:id`, `/vision/sessions/:id/comparison`, `/vision/sessions/:id/unregistered`, `/vision/sessions/:id/unregistered/:id/confirm`, `/vision/sessions/:id/video/start`, `/vision/sessions/:id/video/stop` |
| **Videos** | POST PUT POST GET GET GET | `/videos/upload/initiate`, `/videos/:videoId/chunks/:index`, `/videos/:videoId/upload/complete`, `/videos/:videoId`, `/videos/:videoId/stream`, `/videos/:videoId/download` |
| **Sincronización** | POST POST GET POST | `/sync/pull`, `/sync/push`, `/sync/status`, `/sync/conflicts/:id/resolve` |
| **Reportes** | GET ×5 | `/reports/validations`, `/reports/corrections`, `/reports/reconciliation`, `/reports/dashboard/summary`, `/reports/dashboard/timeline` |
| **Auditoría** | GET GET GET | `/audit/events`, `/audit/events/:id`, `/audit/corrections` |
| **Configuración** | GET PUT GET | `/settings`, `/settings/:key`, `/settings/schema-version` |
| **Modelos IA** | GET POST PATCH DELETE POST GET POST GET | `/models`, `/models/:id`, `/models/:id/trainings`, `/trainings/:id/images` |
| **WebSockets** | WS WS | `/vision/sessions/:id/stream`, `/notifications` |
| **SSE** | GET | `/events/stream` |

**Total**: 102 endpoints REST, 2 canales WebSocket y 1 canal SSE.

## 17. Trazabilidad

| Módulo | Casos de uso | Entidades (modelo ER/Prisma) |
| --- | --- | --- |
| Auth | UC-01 | usuario, rol, permisos, rol_permiso, usuario_rol, refresh_token, dispositivo, evento |
| Usuarios y Roles | UC-18 | usuario, rol, permisos, usuario_rol, rol_permiso, evento |
| Catálogos | UC-18 | categoria, producto, referencia, presentacion, unidad_medida |
| Vehículos | UC-03, UC-04, UC-18 | vehiculo |
| Devoluciones | UC-02, UC-03, UC-04, UC-05, UC-10 | devolucion, detalle_devolucion, vehiculo, validacion, evento |
| Validación | UC-04, UC-06, UC-07, UC-14 | validacion, sesion_validacion, video, evento |
| Consolidados | UC-11, UC-12, UC-13, UC-14 | consolidado, detalle_consolidado, historial_correcion, evento |
| Visión IA | UC-08, UC-09, UC-10, UC-11 | resultado_ia, producto_detectado, producto_no_registrado, zona_conteo, modelo_ia |
| Videos | UC-07, UC-21 | video, sesion_validacion |
| Sincronización | UC-15 | sincronizacion, dispositivo, detalle_consolidado, historial_correcion |
| Reportes | UC-16, UC-17 | devolucion, validacion, sesion_validacion, consolidado, detalle_consolidado, historial_correcion, resultado_ia |
| Auditoría | UC-12, UC-21 | evento, historial_correcion |
| Configuración | UC-19, UC-15 | configuracion |
| Modelos IA | UC-20 | modelo_ia, entrenamiento, imagen_entrenamiento |
