## Context

Estado actual: ER de 26 tablas en `documentacion/angel_vision.drawio.html` (diseñado en draw.io, sin migraciones). Scaffold `apps/backend/prisma/schema.prisma` mínimo (solo `User`, id autoinc, sin enums ni auditoría). Stack: NestJS 10, Prisma 5 (PostgreSQL), móvil offline-first (Flutter/Hive), `services/vision-ai` (resultados de IA). Ver `proposal.md` — Why.

Restricciones: cambio 100% documental; el modelo definitivo se entrega como documento (Markdown + DOCX) y no se aplica al repositorio. El diseño debe ser consistente con el dominio ya documentado (`business-domain`).

## Goals / Non-Goals

**Goals:**
- Definir un esquema Prisma definitivo y profesional: 3FN, CUIDs, enums, índices, unicidad, auditoría, soft delete, versionado, offline y sincronización.
- Entregar el diseño en `documentacion/Modelo_Prisma_Angel_Vision_v1.0.md` y `.docx` (16 secciones + schema completo).
- Servir de contrato único para la futura migración de `apps/backend/prisma/schema.prisma`.

**Non-Goals:**
- No ejecutar migraciones ni `prisma generate`.
- No modificar `apps/backend/prisma/schema.prisma`, ni controladores, servicios ni frontend.
- No resolver conflictos de negocio nuevos (el dominio queda como está documentado).

## Decisions

- **D1 — IDs CUID en todas las tablas.** `@default(cuid())` en cada PK. Alternativas: `serial` (descartado: bloquea la generación offline y expone enumeración), UUID v4 (viable pero más largo y sin orden). CUID es corto, ordenable y generable en cliente.
- **D2 — Convención Prisma idiomatica.** Modelos en `PascalCase`, campos en `camelCase`, nombres físicos de tabla/columna en `snake_case` vía `@@map`/`@map`. Alternativa: mantener los nombres actuales `snake_case` (rechazado: va contra la convención Prisma y dificulta el código TS).
- **D3 — `usuario`↔`rol` N:M vía `UsuarioRol`.** El ER modela un solo rol por usuario (`usuario.id_rol`). Se generaliza a N:M. Alternativa: mantener N:1 (rechazado: un operador puede requerir más de un rol y la auditoría de roles es necesaria).
- **D4 — `rol_permiso` con PK compuesta** `(rolId, permisoId)` en lugar de la columna única `rol_permiso` actual. Alternativa: PK surrogate (rechazado: innecesaria y permite duplicados).
- **D5 — Snapshot del modelo en `resultado_ia`.** FK a `modelo_ia` + campos congelados de `version`, `precision` y nombre. Alternativa: solo FK (rechazado: la versión del modelo cambia con el tiempo y el resultado debe quedar histórico).
- **D6 — Enums para todos los estados** (`EstadoDevolucion`, `EstadoValidacion`, `EstadoSesion`, `EstadoConsolidado`, `EstadoUsuario`, `TipoDeteccion`, `EstadoDeteccion`, `EstadoModeloIA`, `TipoEvento`, `EstadoSincronizacion`). Alternativa: strings libres (rechazado: errores en runtime y sin tipado).
- **D7 — CHECK constraints vía SQL de migración.** Prisma no expresa `CHECK` en `schema.prisma`; los rangos (confianza 0–1, cantidades ≥ 0, bbox ≥ 0, `fecha_fin ≥ fecha_inicio`) se documentan en el diseño y se aplicarán en el SQL de migración. Alternativa: solo validación de aplicación (rechazado: la integridad debe vivir en la BD).
- **D8 — Soft delete con `deletedAt`** en entidades maestras (usuario, producto, referencia, presentación, unidad_medida, categoría, vehículo, modelo_ia) + índice filtrado `@@index([deletedAt])`. Alternativa: borrado físico (rechazado: rompe evidencia y sincronización).
- **D9 — Sincronización LWW con tombstones.** Entidades `Dispositivo`, `Sincronizacion` (cola de operaciones pendientes) y `updatedAt` para último-escritor-gana; conflictos de cantidades requieren confirmación del supervisor. Alternativa: CRDTs (rechazado: sobreingeniería para este dominio).
- **D10 — Entrega MD + DOCX.** `documentacion/Modelo_Prisma_Angel_Vision_v1.0.md` canónico (con el schema Prisma completo embebido en bloque de código) y `.docx` generado por `scratch/generar_modelo_prisma_docx.py` (python-docx), siguiendo el patrón del cambio `documentar-dominio-del-negocio`.

## Risks / Trade-offs

- **Cambio de IDs serial → CUID sobre datos existentes** → Mitigación: el scaffold no tiene datos de producción; la futura migración es greenfield. Si hubiera datos, se haría backfill en tabla auxiliar.
- **CUID no es estándar UUID** → Mitigación: se almacena como `String` (no `@db.Uuid`), compatible con clientes y APIs; se documenta el formato.
- **CHECK no soportado en Prisma** → Mitigación: se declaran en el SQL de migración y se reflejan en la sección de restricciones del entregable.
- **LWW puede sobreescribir la edición del supervisor** → Mitigación: los conflictos sobre cantidades no se resuelven automáticamente; pasan por `historial_correcion` con confirmación humana.
- **Un único `schema.prisma` con ~30 modelos** → Mitigación: se mantiene monolítico por simplicidad; puede modularizarse con Prisma multi-file en el futuro sin cambio de diseño.

## Migration Plan

- No se ejecuta nada en este cambio. Plan futuro (cambio de implementación aparte): (1) reemplazar el contenido de `apps/backend/prisma/schema.prisma` por el modelo definitivo; (2) `prisma migrate dev`; (3) aplicar CHECK constraints vía SQL; (4) seed de roles/permisos; (5) verificar con `prisma validate` y tests de integración. Rollback: `prisma migrate reset` o restaurar el schema anterior (el scaffold actual es versionable en git).

## Open Questions

- **¿Modelar un cliente/destinatario de la devolución?** El dominio documentado solo referencia vehículo; si el negocio requiere rastrear el cliente que devuelve, se añadiría una entidad `cliente` (o `ruta`). No cambia las specs ni el enfoque y puede decidirse en implementación.
- **¿Cantidades de `detalle_consolidado` deben ser versionadas?** Se mantienen como columnas esperado/detectado/aprobado (resumen denormalizado por rendimiento) y las ediciones se auditan vía `historial_correcion`. Si en el futuro se exige reconstrucción punto a punto, se puede versionar el consolidado sin cambiar el diseño base.
