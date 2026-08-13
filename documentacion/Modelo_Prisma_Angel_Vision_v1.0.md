# Modelo Prisma Angel Vision

| Campo | Valor |
| --- | --- |
| **Documento** | Modelo Prisma Angel Vision |
| **Versión** | v1.1 |
| **Estado** | Aprobado |
| **Fuentes** | `angel_vision.drawio.html` (ER de 26 tablas), `Dominio_del_Negocio_Angel_Vision_v1.0.md`, `apps/backend/prisma/schema.prisma` |
| **Tecnología** | Prisma 5 + PostgreSQL 15 |
| **Última actualización** | 2026-08-13 |
| **Historial** | v1.0 (2026-08-06): documento canónico inicial. v1.1 (2026-08-13): alineación con el dominio v1.1 (intentos temporales de grabación como artefactos locales sin persistir, video oficial único por sesión sin complejidad innecesaria, offline-first y sincronización que no sobrescribe la decisión final del supervisor). |

---

## 1. Revisión completa del modelo entidad-relación

Se revisó el ER existente de **26 tablas** (`angel_vision.drawio.html`). El inventario original y los hallazgos son:

| # | Tabla original | Hallazgo principal |
| --- | --- | --- |
| 1 | `usuario` | `correo` sin unicidad; `id_rol` limita a un solo rol; falta auditoría y soft delete. |
| 2 | `rol` | Sin unicidad en `nombre`; sin timestamps. |
| 3 | `permisos` | Sin unicidad en `nombre`; sin timestamps. |
| 4 | `rol_permiso` | PK es una columna `rol_permiso` sin sentido; debe ser PK compuesta `(id_rol, id_permiso)`. |
| 5 | `categoria` | Sin unicidad en `nombre`; sin soft delete. |
| 6 | `producto` | Sin soft delete; FK a `categoria` sin índice. |
| 7 | `Referencia` | Tabla con mayúscula (inconsistente); `codigo` sin unicidad; FKs `id_presentacion`/`id_unidad` sin índice; sin soft delete. |
| 8 | `presentacion` | Sin unicidad en `nombre`. |
| 9 | `unidad_medida` | Sin unicidad en `nombre`. |
| 10 | `vehiculo` | `placa` sin unicidad; sin soft delete. |
| 11 | `devolucion` | `consecutivo` sin unicidad; sin auditoría. |
| 12 | `detalle_devolucion` | Posibles duplicados (referencia repetida en la misma devolución); sin unicidad compuesta. |
| 13 | `validacion` | FK `id_supervisor` correcta; sin fechas auditables. |
| 14 | `sesion_validacion` | Sin restricción de coherencia entre fechas. |
| 15 | `video` | `duracion` y `duracion_segundos` duplican el dato (violación 1FN/3FN); no garantiza "un video oficial por sesión". |
| 16 | `resultado_ia` | Repite `version_modelo`, `modelo_utilizado` y `precision_general` (denormalización) en vez de referenciar `modelo_ia`; `productos_detectados`/`productos_no_detectados` son conteos derivados de otras tablas. |
| 17 | `producto_detectado` | Typos en columnas (`cantifdad_detectada`, `tipo_detectato`); `zona` como texto libre en vez de FK a `zona_conteo`; `bbox` sin índices; faltan tipos (enums). |
| 18 | `producto_no_registrado` | Sin índice por `id_resultado`. |
| 19 | `consolidado` | Estado como texto libre; sin versión ni control de edición. |
| 20 | `detalle_consolidado` | Bien estructurado (esperado/detectado/aprobado); falta unicidad por consolidado+referencia. |
| 21 | `producto_no_registrado` — (ya listado) | — |
| 22 | `zona_conteo` | `cantidad_producto` redundante con `producto_detectado`; falta unicidad (sesión+zona). |
| 23 | `historial_correcion` | `usuario` como texto libre en vez de FK a `usuario`; `cantidad_original`/`cantidad_modificada` no distinguen pacas de unidades. |
| 24 | `evento` | `id_usuario` correcto; falta contexto (IP, dispositivo) y tipo tipado. |
| 25 | `modelo_ia` | Sin unicidad `(nombre, version)`; sin soft delete. |
| 26 | `entrenamiento` | `usuario` como texto libre en vez de FK a `usuario`. |
| 27 | `imagen_entrenamiento` | Sin índice por `id_entrenamiento`; nombre de PK inconsistente (`id_imagene`). |

### Análisis 3FN

- **1FN:** se eliminan los campos multivaluados y duplicados: `resultado_ia.productos_detectados`/`productos_no_detectados` (conteos derivados) y `video.duracion` (duplicado de `duracion_segundos`).
- **2FN:** se eliminan dependencias parciales: `resultado_ia` ya no guarda atributos del modelo (se referencia `modelo_ia` con snapshot de solo lo necesario para el histórico).
- **3FN:** se eliminan dependencias transitivas: `producto_detectado.zona` (texto) pasa a FK de `zona_conteo`; `historial_correcion.usuario` y `entrenamiento.usuario` (texto) pasan a FK de `usuario`.

El resultado es un modelo con **31 modelos Prisma** (26 heredados del ER + 5 nuevos) y **11 enums**.

## 2. Entidades faltantes

| Entidad nueva | Justificación |
| --- | --- |
| **`UsuarioRol`** | El ER limita a un rol por usuario (`usuario.id_rol`). El dominio necesita roles múltiples (operador y supervisor, por ejemplo) con asignación auditada. |
| **`RefreshToken`** | El backend usa JWT (NestJS + JWT). Para sesiones revocables y offline se requieren tokens de refresco persistentes en BD. |
| **`Dispositivo`** | Identidad de los dispositivos móviles (app Flutter) para la estrategia offline/sincronización, push y auditoría de accesos. |
| **`Sincronizacion`** | Cola de operaciones pendientes de sincronización cliente→servidor (entidad, operación, payload, estado, reintentos). |
| **`Configuracion`** | Parámetros del sistema (umbrales de confianza de IA, versiones mínimas, ventanas de sync) en tabla clave-valor. |

## 3. Relaciones nuevas y corregidas

| Relación | Antes (ER) | Después (Prisma) |
| --- | --- | --- |
| `usuario`↔`rol` | N:1 vía `usuario.id_rol` | **N:M** vía `UsuarioRol` (PK compuesta). |
| `rol`↔`permisos` | N:M vía `rol_permiso` | Se mantiene N:M, pero con **PK compuesta** `(rolId, permisoId)`. |
| `producto_detectado.zona` | Texto libre | **FK a `ZonaConteo`** (`zonaId`), opcional. |
| `historial_correcion.usuario` | Texto libre | **FK a `Usuario`** (`usuarioId`). |
| `entrenamiento.usuario` | Texto libre | **FK a `Usuario`** (`usuarioId`). |
| `resultado_ia`→`modelo_ia` | Sin relación (denormalizado) | **FK a `ModeloIA`** + snapshot histórico (`versionModelo`, `precisionGeneral`). |
| `video`→`sesion_validacion` | 1:N | 1:N con **`@@unique([sesionId])`** → garantiza "un único video oficial por sesión". |
| `evento`→`dispositivo` | No existía | FK opcional a `Dispositivo` para auditoría de accesos. |

## 4. Índices necesarios

Índices declarados en el modelo (todas las FK llevan `@@index`):

| Índice | Modelo / columnas | Justificación |
| --- | --- | --- |
| `fk_categoria` | `Producto(categoriaId)` | Filtros por categoría. |
| `fk_producto` | `Referencia(productoId)` | Consulta de referencias por producto. |
| `fk_presentacion` | `Referencia(presentacionId)` | Catálogos. |
| `fk_unidad` | `Referencia(unidadId)` | Catálogos. |
| `fk_vehiculo` | `Devolucion(vehiculoId)` | Devoluciones por vehículo. |
| `idx_devolucion_fecha` | `Devolucion(fecha)` | Rangos de fecha (reportes). |
| `idx_devolucion_estado` | `Devolucion(estado)` | Filtros de estado. |
| `fk_devolucion` | `DetalleDevolucion(devolucionId)` | Líneas por devolución. |
| `fk_referencia_detalle` | `DetalleDevolucion(referenciaId)` | Buscar devoluciones que contienen una referencia. |
| `fk_validacion_devolucion` | `Validacion(devolucionId)` | Validaciones por devolución. |
| `fk_supervisor` | `Validacion(supervisorId)` | Historial del supervisor. |
| `fk_validacion_sesion` | `SesionValidacion(validacionId)` | Sesiones por validación. |
| `fk_sesion_video` | `Video(sesionId)` | Evidencia por sesión. |
| `fk_sesion_resultado` | `ResultadoIA(sesionId)` | Resultados por sesión. |
| `fk_modelo_resultado` | `ResultadoIA(modeloId)` | Desempeño por modelo. |
| `fk_resultado_detectado` | `ProductoDetectado(resultadoId)` | Detecciones por resultado. |
| `fk_referencia_detectado` | `ProductoDetectado(referenciaId)` | Referencias detectadas. |
| `fk_zona_detectado` | `ProductoDetectado(zonaId)` | Conteo por zona. |
| `fk_resultado_no_reg` | `ProductoNoRegistrado(resultadoId)` | No registrados por resultado. |
| `fk_sesion_zona` | `ZonaConteo(sesionId)` | Zonas por sesión. |
| `fk_consolidado_validacion` | `Consolidado(validacionId)` | Consolidados por validación. |
| `fk_consolidado_detalle` | `DetalleConsolidado(consolidadoId)` | Líneas por consolidado. |
| `fk_historial_detalle` | `HistorialCorreccion(detalleConsolidadoId)` | Correcciones por línea. |
| `fk_historial_usuario` | `HistorialCorreccion(usuarioId)` | Correcciones por usuario. |
| `fk_usuario_evento` | `Evento(usuarioId)` | Auditoría por usuario. |
| `fk_modelo_entrenamiento` | `Entrenamiento(modeloId)` | Entrenamientos por modelo. |
| `fk_usuario_entrenamiento` | `Entrenamiento(usuarioId)` | Entrenamientos por responsable. |
| `fk_entrenamiento_imagen` | `ImagenEntrenamiento(entrenamientoId)` | Imágenes por entrenamiento. |
| `idx_usuario_refresh` | `RefreshToken(usuarioId)` | Tokens por usuario. |
| `fk_dispositivo_sync` | `Sincronizacion(dispositivoId)` | Cola por dispositivo. |
| `idx_sync_estado` | `Sincronizacion(estado)` | Procesamiento de la cola. |
| `idx_softdelete` | `@@index([deletedAt])` en cada entidad con soft delete | Consultas que excluyen borrados. |

## 5. Restricciones de integridad

Prisma no expresa `CHECK` en `schema.prisma`; se declaran en el SQL de migración (sección 14). Restricciones definidas:

| Restricción | Aplica a | Condición |
| --- | --- | --- |
| `chk_confianza` | `ResultadoIA.confianzaGeneral`, `ProductoDetectado.confianza`, `ModeloIA.precision` | `0.0 <= valor <= 1.0` |
| `chk_cantidades` | `DetalleDevolucion`, `DetalleConsolidado`, `ProductoDetectado.cantidadDetectada`, `ZonaConteo.cantidadProducto`, `Entrenamiento.cantidadImagenes`, `HistorialCorreccion` | `valor >= 0` |
| `chk_bbox` | `ProductoDetectado.bboxX/Y/Ancho/Alto` | `>= 0` |
| `chk_frames` | `ProductoDetectado.frameInicio/frameFin` | `frameFin >= frameInicio` |
| `chk_fechas` | `Validacion`, `SesionValidacion` | `fechaFin >= fechaInicio` |
| `chk_contenido` | `Referencia.cantidadContenido` | `> 0` |
| `chk_duracion` | `Video.duracionSegundos`, `Video.peso` | `>= 0` |

SQL de ejemplo (se aplicará en la migración):

```sql
ALTER TABLE detalle_consolidado ADD CONSTRAINT chk_cantidades
  CHECK (esperado_pacas >= 0 AND esperado_unidades >= 0 AND detectado_pacas >= 0
         AND detectado_unidades >= 0 AND aprobado_pacas >= 0 AND aprobado_unidades >= 0);

ALTER TABLE producto_detectado ADD CONSTRAINT chk_confianza
  CHECK (confianza >= 0 AND confianza <= 1);

ALTER TABLE sesion_validacion ADD CONSTRAINT chk_fechas
  CHECK (fecha_fin IS NULL OR fecha_fin >= fecha_inicio);
```

## 6. Claves únicas

| Modelo | Clave única | Comentario |
| --- | --- | --- |
| `Usuario` | `correo` | Login único. |
| `Rol` | `nombre` | — |
| `Permiso` | `nombre` | — |
| `Categoria` | `nombre` | — |
| `Presentacion` | `nombre` | — |
| `UnidadMedida` | `nombre` | — |
| `Referencia` | `codigo` | Código de referencia único de negocio. |
| `Vehiculo` | `placa` | — |
| `Devolucion` | `consecutivo` | Consecutivo del ERP. |
| `Video` | `sesionId` | Un único video oficial por sesión. |
| `RefreshToken` | `token` | Token de refresco irrepetible. |
| `Configuracion` | `clave` | — |
| `ModeloIA` | `@@unique([nombre, version])` | Versión por modelo. |
| `DetalleDevolucion` | `@@unique([devolucionId, referenciaId])` | Una línea por referencia en la devolución. |
| `DetalleConsolidado` | `@@unique([consolidadoId, referenciaId])` | Una línea por referencia en el consolidado. |
| `ZonaConteo` | `@@unique([sesionId, numeroZona])` | Zona numerada única por sesión. |
| `UsuarioRol` | `@@id([usuarioId, rolId])` | PK compuesta. |
| `RolPermiso` | `@@id([rolId, permisoId])` | PK compuesta. |

## 7. Enumeraciones

| Enum | Valores | Uso |
| --- | --- | --- |
| `EstadoUsuario` | `ACTIVO`, `INACTIVO`, `BLOQUEADO` | `Usuario.estado` |
| `EstadoVehiculo` | `ACTIVO`, `INACTIVO` | `Vehiculo.estado` |
| `EstadoDevolucion` | `PENDIENTE`, `EN_VALIDACION`, `PROCESANDO`, `FINALIZADA`, `SINCRONIZADA` | `Devolucion.estado` (máquina de estados del dominio) |
| `EstadoValidacion` | `PENDIENTE`, `EN_VALIDACION`, `PROCESANDO`, `FINALIZADA`, `SINCRONIZADA` | `Validacion.estado` |
| `EstadoSesion` | `EN_PROCESO`, `FINALIZADA`, `CANCELADA` | `SesionValidacion.estado` |
| `EstadoConsolidado` | `TEMPORAL`, `FINAL` | `Consolidado.estado` |
| `EstadoReferencia` | `ACTIVO`, `INACTIVO` | `Referencia.estado` |
| `EstadoCatalogo` | `ACTIVO`, `INACTIVO` | `Categoria`, `Producto`, `Presentacion`, `UnidadMedida` |
| `EstadoModeloIA` | `EN_ENTRENAMIENTO`, `ACTIVO`, `ARCHIVADO` | `ModeloIA.estado` |
| `EstadoImagenEntrenamiento` | `ACTIVO`, `INACTIVO` | `ImagenEntrenamiento.estado` |
| `TipoDeteccion` | `ESPERADA`, `NO_ESPERADA`, `DESCONOCIDA` | `ProductoDetectado.tipoDeteccion` |
| `EstadoDeteccion` | `CONFIRMADO`, `PENDIENTE`, `RECHAZADO` | `ProductoDetectado.estadoDeteccion` |
| `TipoEvento` | `LOGIN`, `LOGOUT`, `IMPORTACION`, `VALIDACION`, `CORRECCION`, `EXPORTACION`, `SINCRONIZACION`, `GESTION_USUARIO`, `GESTION_CATALOGO`, `SISTEMA` | `Evento.tipo` |
| `TipoOperacionSync` | `CREAR`, `ACTUALIZAR`, `ELIMINAR` | `Sincronizacion.operacion` |
| `EstadoSincronizacion` | `PENDIENTE`, `ENVIADO`, `CONFLICTO`, `APLICADO`, `FALLIDO` | `Sincronizacion.estado` |

## 8. Campos auditables

| Modelo | `createdAt` | `updatedAt` | `createdById` | `updatedById` |
| --- | --- | --- | --- | --- |
| `Usuario` | ✓ | ✓ | ✓ | ✓ |
| `Rol` | ✓ | ✓ | ✓ | ✓ |
| `Permiso` | ✓ | ✓ | ✓ | ✓ |
| `Categoria` | ✓ | ✓ | ✓ | ✓ |
| `Producto` | ✓ | ✓ | ✓ | ✓ |
| `Presentacion` | ✓ | ✓ | ✓ | ✓ |
| `UnidadMedida` | ✓ | ✓ | ✓ | ✓ |
| `Referencia` | ✓ | ✓ | ✓ | ✓ |
| `Vehiculo` | ✓ | ✓ | ✓ | ✓ |
| `Devolucion` | ✓ | ✓ | ✓ | ✓ |
| `DetalleDevolucion` | ✓ | — | — | — |
| `Validacion` | ✓ | ✓ | ✓ | ✓ |
| `SesionValidacion` | ✓ | ✓ | ✓ | ✓ |
| `Video` | ✓ | ✓ | ✓ | ✓ |
| `ZonaConteo` | ✓ | — | — | — |
| `Consolidado` | ✓ | ✓ | ✓ | ✓ |
| `DetalleConsolidado` | ✓ | ✓ | — | — |
| `HistorialCorreccion` | ✓ | — | ✓ | — |
| `ModeloIA` | ✓ | ✓ | ✓ | ✓ |
| `Entrenamiento` | ✓ | — | ✓ | — |
| `ImagenEntrenamiento` | ✓ | — | — | — |
| `ResultadoIA` | ✓ | — | — | — |
| `ProductoDetectado` | ✓ | — | — | — |
| `ProductoNoRegistrado` | ✓ | — | — | — |
| `Dispositivo` | ✓ | ✓ | ✓ | ✓ |
| `Sincronizacion` | ✓ | ✓ | — | — |
| `Configuracion` | ✓ | ✓ | — | ✓ |

Regla: `createdAt`/`updatedAt` los gestiona la BD (`@default(now())`, `@updatedAt`). `createdById`/`updatedById` almacenan el ID del usuario autenticado (String opcional, sin FK) para no acoplar la auditoría; las FKs de negocio reales (`supervisorId`, `usuarioId` de corrección/entrenamiento) sí son relaciones.

## 9. Soft delete

| Modelo | Campo | Índice |
| --- | --- | --- |
| `Usuario` | `deletedAt DateTime?` | `@@index([deletedAt])` |
| `Categoria` | `deletedAt DateTime?` | `@@index([deletedAt])` |
| `Producto` | `deletedAt DateTime?` | `@@index([deletedAt])` |
| `Presentacion` | `deletedAt DateTime?` | `@@index([deletedAt])` |
| `UnidadMedida` | `deletedAt DateTime?` | `@@index([deletedAt])` |
| `Referencia` | `deletedAt DateTime?` | `@@index([deletedAt])` |
| `Vehiculo` | `deletedAt DateTime?` | `@@index([deletedAt])` |
| `ModeloIA` | `deletedAt DateTime?` | `@@index([deletedAt])` |

Convención: una fila está activa cuando `deletedAt IS NULL`. El borrado nunca es físico (protege evidencia y sincronización). En sincronización, el borrado lógico genera un **tombstone** que se replica a los clientes.

## 10. Históricos

- **`HistorialCorreccion`**: cada ajuste del supervisor sobre `detalle_consolidado` queda registrado con `usuarioId` (FK), `motivo`, `fecha`, cantidades originales y modificadas **separadas por pacas y unidades** (`cantidadOriginalPacas`, `cantidadOriginalUnidades`, `cantidadModificadaPacas`, `cantidadModificadaUnidades`). Invariante: no se modifica el consolidado sin registrar la corrección.
- **`ResultadoIA`** conserva el snapshot del modelo (versión y precisión) para auditoría del desempeño histórico.
- **`Evento`** es la bitácora de auditoría de toda acción relevante (importación, validación, corrección, sincronización, gestión).
- **`Sincronizacion`** conserva el histórico de operaciones aplicadas por dispositivo (para reprocesar fallos).

## 11. Estrategia de versionado

1. **Migraciones con Prisma Migrate**: `prisma migrate dev` en desarrollo y `prisma migrate deploy` en producción; cada cambio de esquema genera una migración versionada en `apps/backend/prisma/migrations/`.
2. **Versión de esquema consultable**: tabla `Configuracion` con la clave `schema_version` (ej. `1.0.0`), actualizada en cada migración.
3. **Compatibilidad cliente-servidor**: los clientes móviles consultan la versión mínima compatible (`Configuracion.clave = 'min_schema_version'`); si su versión local es menor, se bloquea la sincronización y se exige actualización de la app.
4. **Rollback**: `prisma migrate resolve` para marcar/desmarcar migraciones; el despliegue es aditivo siempre que sea posible (solo `ADD COLUMN`/`CREATE INDEX`).

## 12. Estrategia offline

- **IDs generados en cliente**: todas las PK son CUID (`@default(cuid())`), generables offline en el dispositivo móvil sin depender del servidor.
- **Timestamps en cliente**: `createdAt`/`updatedAt` los fija el dispositivo (protocolo `RFC 3339`) y el servidor los acepta como autoritativos para LWW.
- **Almacén local del móvil**: la app Flutter persiste una copia local (Hive/SQLite) del subconjunto de catálogos y de sus operaciones pendientes.
- **Intentos temporales de grabación**: durante la sesión, los intentos de video que el supervisor descarta se conservan solo como **artefactos locales temporales** del dispositivo (reemplazables) y **no se persisten** como videos; solo el video oficial seleccionado al finalizar se sincroniza como evidencia.
- **Catálogos sincronizables**: `Categoria`, `Producto`, `Presentacion`, `UnidadMedida`, `Referencia`, `Vehiculo`, `ModeloIA` se descargan al dispositivo (con `deletedAt` para aplicar tombstones).
- **Creación offline**: el supervisor puede iniciar una validación sin conexión; las operaciones se encolan localmente y se publican al recuperar red.

## 13. Estrategia de sincronización

1. **Cola `Sincronizacion`**: cada operación pendiente (CREAR/ACTUALIZAR/ELIMINAR) se registra con `dispositivoId`, `entidad`, `registroId`, `payload` (JSON) y `estado`.
2. **Pull primero, push después**: al reconectar, el dispositivo (a) descarga catálogos/tombstones nuevos, (b) sube sus operaciones pendientes.
3. **Resolución de conflictos — LWW**: para campos no críticos se aplica último-escritor-gana comparando `updatedAt`.
4. **Conflictos de cantidades**: si dos dispositivos editan la misma cantidad, la operación pasa a estado `CONFLICTO` y **se resuelve con confirmación del supervisor** (registrando el resultado en `HistorialCorreccion`); nunca se resuelve automáticamente.
5. **No sobrescritura de la decisión humana**: la sincronización **no sobrescribe la decisión final del supervisor**; los datos locales de la IA nunca reemplazan un consolidado aprobado y el conflicto queda registrado con trazabilidad.
6. **Tombstones**: los borrados lógicos (`deletedAt`) se replican como tombstones para no resucitar registros borrados.
7. **Reintentos**: `Sincronizacion.intentos` y `ultimoError` permiten reprocesar; tras `N` intentos fallidos el estado pasa a `FALLIDO` y requiere revisión.

## 14. Modelo Prisma completo

```prisma
generator client {
  provider = "prisma-client-js"
}

datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

// ============================ ENUMS ============================

enum EstadoUsuario {
  ACTIVO
  INACTIVO
  BLOQUEADO
}

enum EstadoVehiculo {
  ACTIVO
  INACTIVO
}

enum EstadoDevolucion {
  PENDIENTE
  EN_VALIDACION
  PROCESANDO
  FINALIZADA
  SINCRONIZADA
}

enum EstadoValidacion {
  PENDIENTE
  EN_VALIDACION
  PROCESANDO
  FINALIZADA
  SINCRONIZADA
}

enum EstadoSesion {
  EN_PROCESO
  FINALIZADA
  CANCELADA
}

enum EstadoConsolidado {
  TEMPORAL
  FINAL
}

enum EstadoReferencia {
  ACTIVO
  INACTIVO
}

enum EstadoCatalogo {
  ACTIVO
  INACTIVO
}

enum EstadoModeloIA {
  EN_ENTRENAMIENTO
  ACTIVO
  ARCHIVADO
}

enum EstadoImagenEntrenamiento {
  ACTIVO
  INACTIVO
}

enum TipoDeteccion {
  ESPERADA
  NO_ESPERADA
  DESCONOCIDA
}

enum EstadoDeteccion {
  CONFIRMADO
  PENDIENTE
  RECHAZADO
}

enum TipoEvento {
  LOGIN
  LOGOUT
  IMPORTACION
  VALIDACION
  CORRECCION
  EXPORTACION
  SINCRONIZACION
  GESTION_USUARIO
  GESTION_CATALOGO
  SISTEMA
}

enum TipoOperacionSync {
  CREAR
  ACTUALIZAR
  ELIMINAR
}

enum EstadoSincronizacion {
  PENDIENTE
  ENVIADO
  CONFLICTO
  APLICADO
  FALLIDO
}

// ==================== IDENTIDAD Y ACCESO ====================

model Usuario {
  id            String          @id @default(cuid())
  nombres       String
  apellidos     String
  correo        String          @unique
  passwordHash  String          @map("password_hash")
  estado        EstadoUsuario   @default(ACTIVO)
  ultimoAcceso  DateTime?       @map("ultimo_acceso")
  fechaCreacion DateTime        @default(now()) @map("fecha_creacion")
  createdAt     DateTime        @default(now())
  updatedAt     DateTime        @updatedAt
  createdById   String?         @map("created_by_id")
  updatedById   String?         @map("updated_by_id")
  deletedAt     DateTime?

  roles            UsuarioRol[]
  refreshTokens    RefreshToken[]
  validaciones     Validacion[]
  eventos          Evento[]
  entrenamientos   Entrenamiento[]
  historialCorrecciones HistorialCorreccion[]

  @@map("usuario")
  @@index([deletedAt])
  @@index([estado])
}

model Rol {
  id          String    @id @default(cuid())
  nombre      String    @unique
  descripcion String?
  createdAt   DateTime  @default(now())
  updatedAt   DateTime  @updatedAt
  createdById String?   @map("created_by_id")
  updatedById String?   @map("updated_by_id")
  deletedAt   DateTime?

  usuarios  UsuarioRol[]
  permisos  RolPermiso[]

  @@map("rol")
  @@index([deletedAt])
}

model Permiso {
  id          String    @id @default(cuid())
  nombre      String    @unique
  descripcion String?
  createdAt   DateTime  @default(now())
  updatedAt   DateTime  @updatedAt
  createdById String?   @map("created_by_id")
  updatedById String?   @map("updated_by_id")
  deletedAt   DateTime?

  roles RolPermiso[]

  @@map("permisos")
  @@index([deletedAt])
}

model UsuarioRol {
  usuarioId String   @map("id_usuario")
  rolId     String   @map("id_rol")
  asignadoPor String? @map("asignado_por")
  createdAt DateTime @default(now())

  usuario Usuario @relation(fields: [usuarioId], references: [id], onDelete: Cascade)
  rol     Rol     @relation(fields: [rolId], references: [id], onDelete: Cascade)

  @@id([usuarioId, rolId])
  @@map("usuario_rol")
}

model RolPermiso {
  rolId     String   @map("id_rol")
  permisoId String   @map("id_permiso")
  createdAt DateTime @default(now())

  rol     Rol     @relation(fields: [rolId], references: [id], onDelete: Cascade)
  permiso Permiso @relation(fields: [permisoId], references: [id], onDelete: Cascade)

  @@id([rolId, permisoId])
  @@map("rol_permiso")
}

model RefreshToken {
  id          String    @id @default(cuid())
  usuarioId   String    @map("id_usuario")
  token       String    @unique
  expiracion  DateTime
  revocado    Boolean   @default(false)
  revocadoEn  DateTime? @map("revocado_en")
  createdAt   DateTime  @default(now())

  usuario Usuario @relation(fields: [usuarioId], references: [id], onDelete: Cascade)

  @@map("refresh_token")
  @@index([usuarioId])
}

model Evento {
  id            String    @id @default(cuid())
  usuarioId     String?   @map("id_usuario")
  dispositivoId String?   @map("id_dispositivo")
  tipo          TipoEvento
  descripcion   String?
  ip            String?
  metadata      Json?
  fecha         DateTime  @default(now())

  usuario    Usuario?    @relation(fields: [usuarioId], references: [id])
  dispositivo Dispositivo? @relation(fields: [dispositivoId], references: [id])

  @@map("evento")
  @@index([usuarioId])
  @@index([dispositivoId])
  @@index([fecha])
}

// ========================= CATÁLOGOS =========================

model Categoria {
  id          String         @id @default(cuid())
  nombre      String         @unique
  descripcion String?
  estado      EstadoCatalogo @default(ACTIVO)
  createdAt   DateTime       @default(now())
  updatedAt   DateTime       @updatedAt
  createdById String?        @map("created_by_id")
  updatedById String?        @map("updated_by_id")
  deletedAt   DateTime?

  productos Producto[]

  @@map("categoria")
  @@index([deletedAt])
}

model Producto {
  id          String         @id @default(cuid())
  categoriaId String         @map("id_categoria")
  nombre      String
  descripcion String?
  estado      EstadoCatalogo @default(ACTIVO)
  createdAt   DateTime       @default(now())
  updatedAt   DateTime       @updatedAt
  createdById String?        @map("created_by_id")
  updatedById String?        @map("updated_by_id")
  deletedAt   DateTime?

  categoria  Categoria   @relation(fields: [categoriaId], references: [id])
  referencias Referencia[]

  @@map("producto")
  @@index([categoriaId])
  @@index([deletedAt])
}

model Presentacion {
  id          String         @id @default(cuid())
  nombre      String         @unique
  descripcion String?
  estado      EstadoCatalogo @default(ACTIVO)
  createdAt   DateTime       @default(now())
  updatedAt   DateTime       @updatedAt
  createdById String?        @map("created_by_id")
  updatedById String?        @map("updated_by_id")
  deletedAt   DateTime?

  referencias Referencia[]

  @@map("presentacion")
  @@index([deletedAt])
}

model UnidadMedida {
  id          String         @id @default(cuid())
  nombre      String         @unique
  abreviatura String?
  estado      EstadoCatalogo @default(ACTIVO)
  createdAt   DateTime       @default(now())
  updatedAt   DateTime       @updatedAt
  createdById String?        @map("created_by_id")
  updatedById String?        @map("updated_by_id")
  deletedAt   DateTime?

  referencias Referencia[]

  @@map("unidad_medida")
  @@index([deletedAt])
}

model Referencia {
  id                String           @id @default(cuid())
  productoId        String           @map("id_producto")
  codigo            String           @unique
  descripcion       String?
  presentacionId    String           @map("id_presentacion")
  cantidadContenido Decimal?         @map("cantidad_contenido")
  unidadId          String           @map("id_unidad")
  estado            EstadoReferencia @default(ACTIVO)
  fechaCreacion     DateTime         @default(now()) @map("fecha_creacion")
  createdAt         DateTime         @default(now())
  updatedAt         DateTime         @updatedAt
  createdById       String?          @map("created_by_id")
  updatedById       String?          @map("updated_by_id")
  deletedAt         DateTime?

  producto            Producto              @relation(fields: [productoId], references: [id])
  presentacion        Presentacion          @relation(fields: [presentacionId], references: [id])
  unidad              UnidadMedida          @relation(fields: [unidadId], references: [id])
  detalleDevoluciones DetalleDevolucion[]
  productoDetectados  ProductoDetectado[]
  detalleConsolidados DetalleConsolidado[]

  @@map("referencia")
  @@index([productoId])
  @@index([presentacionId])
  @@index([unidadId])
  @@index([deletedAt])
}

// ================= LOGÍSTICA DE DEVOLUCIONES =================

model Vehiculo {
  id        String        @id @default(cuid())
  placa     String        @unique
  estado    EstadoVehiculo @default(ACTIVO)
  createdAt DateTime      @default(now())
  updatedAt DateTime      @updatedAt
  createdById String?     @map("created_by_id")
  updatedById String?     @map("updated_by_id")
  deletedAt DateTime?

  devoluciones Devolucion[]

  @@map("vehiculo")
  @@index([deletedAt])
}

model Devolucion {
  id            String           @id @default(cuid())
  vehiculoId    String           @map("id_vehiculo")
  consecutivo   String           @unique
  fecha         DateTime
  estado        EstadoDevolucion @default(PENDIENTE)
  excelOriginal String?          @map("excel_original")
  createdAt     DateTime         @default(now())
  updatedAt     DateTime         @updatedAt
  createdById   String?          @map("created_by_id")
  updatedById   String?          @map("updated_by_id")
  deletedAt     DateTime?

  vehiculo      Vehiculo          @relation(fields: [vehiculoId], references: [id])
  detalles      DetalleDevolucion[]
  validaciones  Validacion[]

  @@map("devolucion")
  @@index([vehiculoId])
  @@index([fecha])
  @@index([estado])
  @@index([deletedAt])
}

model DetalleDevolucion {
  id             String  @id @default(cuid())
  devolucionId   String  @map("id_devolucion")
  referenciaId   String  @map("id_referencia")
  cantidadPacas  Int     @map("cantidad_pacas")
  cantidadUnidades Int?  @map("cantidad_unidades")
  createdAt      DateTime @default(now())

  devolucion Devolucion @relation(fields: [devolucionId], references: [id], onDelete: Cascade)
  referencia Referencia @relation(fields: [referenciaId], references: [id])

  @@unique([devolucionId, referenciaId])
  @@map("detalle_devolucion")
  @@index([devolucionId])
  @@index([referenciaId])
}

// ================= VALIDACIÓN DE DEVOLUCIONES =================

model Validacion {
  id            String           @id @default(cuid())
  devolucionId  String           @map("id_devolucion")
  supervisorId  String           @map("id_supervisor")
  estado        EstadoValidacion @default(PENDIENTE)
  fechaInicio   DateTime?        @map("fecha_inicio")
  fechaFin      DateTime?        @map("fecha_fin")
  createdAt     DateTime         @default(now())
  updatedAt     DateTime         @updatedAt
  createdById   String?          @map("created_by_id")
  updatedById   String?          @map("updated_by_id")

  devolucion Devolucion         @relation(fields: [devolucionId], references: [id])
  supervisor Usuario            @relation(fields: [supervisorId], references: [id])
  sesiones   SesionValidacion[]
  consolidados Consolidado[]

  @@map("validacion")
  @@index([devolucionId])
  @@index([supervisorId])
  @@index([estado])
}

model SesionValidacion {
  id           String        @id @default(cuid())
  validacionId String        @map("id_validacion")
  fechaInicio  DateTime      @map("fecha_inicio")
  fechaFin     DateTime?     @map("fecha_fin")
  estado       EstadoSesion  @default(EN_PROCESO)
  createdAt    DateTime      @default(now())
  updatedAt    DateTime      @updatedAt

  validacion  Validacion         @relation(fields: [validacionId], references: [id], onDelete: Cascade)
  videos      Video[]
  resultados  ResultadoIA[]
  zonas       ZonaConteo[]

  @@map("sesion_validacion")
  @@index([validacionId])
  @@index([estado])
}

model Video {
  id               String   @id @default(cuid())
  sesionId         String   @map("id_sesion")
  ruta             String
  duracionSegundos Float?   @map("duracion_segundos")
  versionIA        String?  @map("version_ia")
  fps              Int?
  resolucion       String?
  peso             Float?
  createdAt        DateTime @default(now())
  updatedAt        DateTime @updatedAt

  sesion SesionValidacion @relation(fields: [sesionId], references: [id], onDelete: Cascade)

  @@unique([sesionId])
  @@map("video")
  @@index([sesionId])
}

model ZonaConteo {
  id              String   @id @default(cuid())
  sesionId        String   @map("id_sesion")
  numeroZona      Int      @map("numero_zona")
  estado          EstadoCatalogo @default(ACTIVO)
  cantidadProducto Int?    @map("cantidad_producto")
  createdAt       DateTime @default(now())

  sesion    SesionValidacion  @relation(fields: [sesionId], references: [id], onDelete: Cascade)
  detecciones ProductoDetectado[]

  @@unique([sesionId, numeroZona])
  @@map("zona_conteo")
  @@index([sesionId])
}

model Consolidado {
  id            String            @id @default(cuid())
  validacionId  String            @map("id_validacion")
  fecha         DateTime
  estado        EstadoConsolidado @default(TEMPORAL)
  version       Int               @default(1)
  finalizadoPor String?           @map("finalizado_por")
  createdAt     DateTime          @default(now())
  updatedAt     DateTime          @updatedAt
  createdById   String?           @map("created_by_id")
  updatedById   String?           @map("updated_by_id")

  validacion Validacion            @relation(fields: [validacionId], references: [id], onDelete: Cascade)
  detalles   DetalleConsolidado[]

  @@map("consolidado")
  @@index([validacionId])
  @@index([estado])
}

model DetalleConsolidado {
  id                    String   @id @default(cuid())
  consolidadoId         String   @map("id_consolidado")
  referenciaId          String   @map("id_referencia")
  esperadoPacas         Int?     @map("esperado_pacas")
  esperadoUnidades      Int?     @map("esperado_unidades")
  detectadoPacas        Int?     @map("detectado_pacas")
  detectadoUnidades     Int?     @map("detectado_unidades")
  aprobadoPacas         Int?     @map("aprobado_pacas")
  aprobadoUnidades      Int?     @map("aprobado_unidades")
  observacion           String?
  createdAt             DateTime @default(now())
  updatedAt             DateTime @updatedAt

  consolidado Consolidado         @relation(fields: [consolidadoId], references: [id], onDelete: Cascade)
  referencia  Referencia          @relation(fields: [referenciaId], references: [id])
  historiales HistorialCorreccion[]

  @@unique([consolidadoId, referenciaId])
  @@map("detalle_consolidado")
  @@index([consolidadoId])
  @@index([referenciaId])
}

model HistorialCorreccion {
  id                        String   @id @default(cuid())
  detalleConsolidadoId      String   @map("id_detalle_consolidado")
  usuarioId                 String   @map("id_usuario")
  cantidadOriginalPacas     Int?     @map("cantidad_original_pacas")
  cantidadOriginalUnidades  Int?     @map("cantidad_original_unidades")
  cantidadModificadaPacas   Int?     @map("cantidad_modificada_pacas")
  cantidadModificadaUnidades Int?    @map("cantidad_modificada_unidades")
  motivo                    String
  fecha                     DateTime @default(now())
  createdAt                 DateTime @default(now())

  detalleConsolidado DetalleConsolidado @relation(fields: [detalleConsolidadoId], references: [id], onDelete: Cascade)
  usuario            Usuario            @relation(fields: [usuarioId], references: [id])

  @@map("historial_correcion")
  @@index([detalleConsolidadoId])
  @@index([usuarioId])
}

// ==================== INTELIGENCIA ARTIFICIAL ====================

model ModeloIA {
  id                 String         @id @default(cuid())
  nombre             String
  version            String
  fechaEntrenamiento DateTime?      @map("fecha_entrenamiento")
  precision          Float?
  estado             EstadoModeloIA @default(EN_ENTRENAMIENTO)
  createdAt          DateTime       @default(now())
  updatedAt          DateTime       @updatedAt
  createdById        String?        @map("created_by_id")
  updatedById        String?        @map("updated_by_id")
  deletedAt          DateTime?

  entrenamientos Entrenamiento[]
  resultados     ResultadoIA[]

  @@unique([nombre, version])
  @@map("modelo_ia")
  @@index([estado])
  @@index([deletedAt])
}

model Entrenamiento {
  id               String    @id @default(cuid())
  modeloId         String    @map("id_modelo")
  usuarioId        String    @map("id_usuario")
  fecha            DateTime  @default(now())
  cantidadImagenes Int       @map("cantidad_imagenes")
  observacion      String?
  createdAt        DateTime  @default(now())

  modelo   ModeloIA            @relation(fields: [modeloId], references: [id], onDelete: Cascade)
  usuario  Usuario             @relation(fields: [usuarioId], references: [id])
  imagenes ImagenEntrenamiento[]

  @@map("entrenamiento")
  @@index([modeloId])
  @@index([usuarioId])
}

model ImagenEntrenamiento {
  id              String                    @id @default(cuid())
  entrenamientoId String                    @map("id_entrenamiento")
  ruta            String
  etiqueta        String
  estado          EstadoImagenEntrenamiento @default(ACTIVO)
  createdAt       DateTime                  @default(now())

  entrenamiento Entrenamiento @relation(fields: [entrenamientoId], references: [id], onDelete: Cascade)

  @@map("imagen_entrenamiento")
  @@index([entrenamientoId])
}

model ResultadoIA {
  id               String   @id @default(cuid())
  sesionId         String   @map("id_sesion")
  modeloId         String   @map("id_modelo")
  confianzaGeneral Float?   @map("confianza_general")
  precisionGeneral Float?   @map("precision_general")
  versionModelo    String?  @map("version_modelo")
  createdAt        DateTime @default(now())

  sesion              SesionValidacion      @relation(fields: [sesionId], references: [id], onDelete: Cascade)
  modelo              ModeloIA              @relation(fields: [modeloId], references: [id])
  productoDetectados  ProductoDetectado[]
  productoNoRegistrados ProductoNoRegistrado[]

  @@map("resultado_ia")
  @@index([sesionId])
  @@index([modeloId])
}

model ProductoDetectado {
  id                String           @id @default(cuid())
  resultadoId       String           @map("id_resultado")
  referenciaId      String?          @map("id_referencia")
  zonaId            String?          @map("id_zona")
  nombreDetectado   String?          @map("nombre_detectado")
  cantidadDetectada Int              @map("cantidad_detectada")
  tipoDeteccion     TipoDeteccion    @default(ESPERADA)
  confianza         Float?
  estabaEnLaFactura Boolean?         @map("estaba_en_la_factura")
  observacion       String?
  bboxX             Float?           @map("bbox_x")
  bboxY             Float?           @map("bbox_y")
  bboxAncho         Float?           @map("bbox_ancho")
  bboxAlto          Float?           @map("bbox_alto")
  frameInicio       Int?             @map("frame_inicio")
  frameFin          Int?             @map("frame_fin")
  estadoDeteccion   EstadoDeteccion  @default(PENDIENTE)
  createdAt         DateTime         @default(now())

  resultado ResultadoIA     @relation(fields: [resultadoId], references: [id], onDelete: Cascade)
  referencia Referencia?    @relation(fields: [referenciaId], references: [id])
  zona       ZonaConteo?    @relation(fields: [zonaId], references: [id])

  @@map("producto_detectado")
  @@index([resultadoId])
  @@index([referenciaId])
  @@index([zonaId])
}

model ProductoNoRegistrado {
  id              String   @id @default(cuid())
  resultadoId     String   @map("id_resultado")
  nombreDetectado String   @map("nombre_detectado")
  imagen          String?
  estado          EstadoCatalogo @default(ACTIVO)
  fecha           DateTime @default(now())

  resultado ResultadoIA @relation(fields: [resultadoId], references: [id], onDelete: Cascade)

  @@map("producto_no_registrado")
  @@index([resultadoId])
}

// ==================== OFFLINE Y SINCRONIZACIÓN ====================

model Dispositivo {
  id                String    @id @default(cuid())
  nombre            String?
  plataforma        String?
  modelo            String?
  appVersion        String?   @map("app_version")
  tokenNotificacion String?   @map("token_notificacion")
  ultimoAcceso      DateTime? @map("ultimo_acceso")
  createdAt         DateTime  @default(now())
  updatedAt         DateTime  @updatedAt
  deletedAt         DateTime?

  eventos         Evento[]
  sincronizaciones Sincronizacion[]

  @@map("dispositivo")
  @@index([deletedAt])
}

model Sincronizacion {
  id            String               @id @default(cuid())
  dispositivoId String               @map("id_dispositivo")
  entidad       String
  operacion     TipoOperacionSync
  registroId    String               @map("registro_id")
  payload       Json?
  estado        EstadoSincronizacion @default(PENDIENTE)
  intentos      Int                  @default(0)
  ultimoError   String?              @map("ultimo_error")
  createdAt     DateTime             @default(now())
  updatedAt     DateTime             @updatedAt

  dispositivo Dispositivo @relation(fields: [dispositivoId], references: [id], onDelete: Cascade)

  @@map("sincronizacion")
  @@index([dispositivoId])
  @@index([estado])
  @@index([entidad])
}

model Configuracion {
  id           String    @id @default(cuid())
  clave        String    @unique
  valor        String
  descripcion  String?
  actualizadoPor String? @map("actualizado_por")
  createdAt    DateTime  @default(now())
  updatedAt    DateTime  @updatedAt

  @@map("configuracion")
}
```

## 15. Explicación de cada tabla

### Identidad y Acceso
- **`usuario`** (`Usuario`): actores del sistema. Conserva `password_hash` (argon2), `correo` único, estado, soft delete y auditoría. Un usuario puede tener varios roles vía `usuario_rol`.
- **`rol`** (`Rol`): roles funcionales (Operador ERP, Supervisor, Administrador). Nombre único.
- **`permisos`** (`Permiso`): permisos individuales. Nombre único.
- **`usuario_rol`** (`UsuarioRol`): asignación M:N usuario↔rol con PK compuesta y `asignadoPor` para auditoría.
- **`rol_permiso`** (`RolPermiso`): asignación M:N rol↔permiso con PK compuesta.
- **`refresh_token`** (`RefreshToken`): tokens de refresco de sesión, revocables, con expiración.
- **`evento`** (`Evento`): bitácora de auditoría tipada (`TipoEvento`), opcionalmente ligada a usuario y dispositivo, con IP y metadata JSON.

### Catálogos
- **`categoria`** (`Categoria`): categorías de productos.
- **`producto`** (`Producto`): productos de la empresa, agrupados por categoría.
- **`presentacion`** (`Presentacion`): presentaciones de empaque (400 ml, 1000 ml, etc.).
- **`unidad_medida`** (`UnidadMedida`): unidades (pacas, unidades, etc.).
- **`referencia`** (`Referencia`): combinación única de producto + presentación + contenido + unidad; `codigo` único de negocio. Es la entidad central de los catálogos.

### Logística de Devoluciones
- **`vehiculo`** (`Vehiculo`): vehículo de la devolución, identificado por `placa` única.
- **`devolucion`** (`Devolucion`): devolución proveniente del ERP, con `consecutivo` único, `excelOriginal`, estado de máquina y auditoría.
- **`detalle_devolucion`** (`DetalleDevolucion`): líneas esperadas de la devolución (referencia + pacas/unidades), con unicidad por devolución+referencia.

### Validación de Devoluciones
- **`validacion`** (`Validacion`): proceso de validación de una devolución por un supervisor, con estado y fechas.
- **`sesion_validacion`** (`SesionValidacion`): sesión de grabación/validación con fechas y estado.
- **`video`** (`Video`): evidencia oficial; **un único video por sesión** (`@@unique([sesionId])`), con metadatos (fps, resolución, peso, duración en segundos). Los **intentos temporales** de grabación que el supervisor descarta se mantienen solo como archivos locales del dispositivo durante la sesión y no requieren persistencia en BD (no se agregan tablas ni campos para representarlos).
- **`zona_conteo`** (`ZonaConteo`): zonas del recorrido para la memoria espacial de la IA; únicas por sesión+numero.
- **`consolidado`** (`Consolidado`): resultado de la validación (temporal→final), con versión y control de edición.
- **`detalle_consolidado`** (`DetalleConsolidado`): líneas esperado/detectado/aprobado por referencia.
- **`historial_correcion`** (`HistorialCorreccion`): correcciones del supervisor con usuario (FK), motivo, y cantidades originales/modificadas por pacas y unidades.

### Inteligencia Artificial
- **`modelo_ia`** (`ModeloIA`): modelos de visión con versión y precisión, únicos por nombre+versión.
- **`entrenamiento`** (`Entrenamiento`): entrenamientos por modelo con responsable (FK a `usuario`) y observación.
- **`imagen_entrenamiento`** (`ImagenEntrenamiento`): imágenes etiquetadas usadas en el entrenamiento.
- **`resultado_ia`** (`ResultadoIA`): resultado global del análisis de una sesión, con FK a `modelo_ia` y snapshot histórico de versión/precisión.
- **`producto_detectado`** (`ProductoDetectado`): detecciones individuales (tipadas: esperada/no esperada/desconocida) con bbox, frames, confianza y **FK a zona**.
- **`producto_no_registrado`** (`ProductoNoRegistrado`): productos encontrados que no estaban en la devolución.

### Offline y Sincronización
- **`dispositivo`** (`Dispositivo`): dispositivos móviles con versión de app y token de notificaciones.
- **`sincronizacion`** (`Sincronizacion`): cola de operaciones pendientes (crear/actualizar/eliminar) con payload, estado, intentos y errores.
- **`configuracion`** (`Configuracion`): parámetros clave-valor del sistema (versión de esquema, umbrales, versiones mínimas).

## 16. Justificación técnica

| # | Decisión | Alternativas descartadas | Razón |
| --- | --- | --- | --- |
| D1 | **CUID como PK** en todas las tablas | `serial`/autoinc; UUID v4 | `serial` impide la generación offline y expone enumeración; UUID v4 es más largo y no ordenable. CUID es corto, ordenable y generable en cliente. |
| D2 | **Modelos PascalCase + `@@map` snake_case** | Mantener nombres `snake_case` en Prisma | Convención idiomatica de Prisma; el `@@map` preserva los nombres físicos del ER original para compatibilidad. |
| D3 | **`usuario`↔`rol` N:M** vía `UsuarioRol` | Mantener `usuario.id_rol` N:1 | Un operador puede acumular roles; se audita la asignación (`asignadoPor`). |
| D4 | **PK compuesta en `rol_permiso`** | PK surrogate | Evita duplicados y expresa la relación directamente. |
| D5 | **FK + snapshot en `resultado_ia`** | Solo FK; solo snapshot | Solo FK pierde el histórico; solo snapshot rompe la trazabilidad con el modelo. Ambos juntos garantizan integridad histórica. |
| D6 | **Enums Prisma** para estados | Strings libres | Tipado en tiempo de compilación, sin errores de runtime, valores documentados. |
| D7 | **CHECK constraints en SQL** | Solo validación de aplicación | La integridad debe vivir en la BD; Prisma no expresa CHECK en el schema. |
| D8 | **Soft delete con tombstones** | Borrado físico | Preserva evidencia, auditoría y sincronización; el borrado físico rompería FKs históricos. |
| D9 | **Sync LWW + cola + confirmación humana** | CRDTs | CRDTs es sobreingeniería para este dominio; la confirmación del supervisor es una regla de negocio irrenunciable. |
| D10 | **`@@unique([sesionId])` en `video`** | Permitir varios videos; modelar los intentos temporales como entidad | Regla de negocio: solo existe un **video oficial** por sesión. Los intentos temporales se manejan como artefactos locales temporales del dispositivo durante la sesión, sin persistir entidades ni campos adicionales (no se agrega complejidad innecesaria). |

### Decisión sobre los "conteos derivados"
`resultado_ia.productos_detectados` / `productos_no_detectados` (conteos) se eliminan por ser derivables de `producto_detectado` y `producto_no_registrado` (3FN). Si en el futuro se necesitan como materialización por rendimiento, se calcularían con vistas o índices, sin cambiar el modelo.

### Compatibilidad con el dominio
El modelo respeta las reglas del negocio documentadas: la IA solo sugiere (los estados de detección `CONFIRMADO`/`RECHAZADO` y el flujo consolidado→corrección lo reflejan), el supervisor tiene la decisión final (`HistorialCorreccion` + `finalizadoPor`), una devolución pertenece a un vehículo, un video oficial por sesión, y toda modificación queda auditada.
