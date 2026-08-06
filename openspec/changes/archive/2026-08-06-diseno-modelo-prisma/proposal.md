## Why

El modelo entidad-relación actual de Angel Vision (`documentacion/angel_vision.drawio.html`, 26 tablas) no es directamente implementable con Prisma: usa PKs autoincrementales que rompen la estrategia offline-first, relaciones mal normalizadas (`rol_permiso` sin PK compuesta), campos denormalizados y redundantes (`resultado_ia` repite el modelo, `video.duracion` duplica a `duracion_segundos`), texto libre donde debería haber claves foráneas (`entrenamiento.usuario`, `historial_correcion.usuario`, `producto_detectado.zona`), typos en columnas, y carece de enums, índices, unicidad, auditoría, soft delete y de una estrategia de versionado/sincronización. Se necesita un diseño profesional y definitivo del modelo de datos antes de escribir ninguna migración.

## What Changes

- Revisión y normalización a 3FN del ER completo (26 tablas) sin romper las reglas de negocio documentadas.
- Entidades faltantes añadidas: `Dispositivo`, `Sincronizacion`, `UsuarioRol` (relación M:N), `RefreshToken`, `Configuracion`.
- Relaciones nuevas y corregidas: `usuario`↔`rol` M:N, `producto_detectado.zona` pasa a FK de `zona_conteo`, `entrenamiento.usuario` y `historial_correcion.usuario` pasan a FK de `usuario`, `resultado_ia` referencia a `modelo_ia` (con snapshot histórico).
- Migración de PKs autoincrementales a **UUID (CUID)** en todas las entidades para permitir generación de IDs offline.
- Enums Prisma para todos los estados del dominio (devolución, validación, sesión, consolidado, usuario, detección, modelo IA, evento, sincronización).
- Índices sobre FKs y consultas frecuentes, claves únicas (correo, código de referencia, placa, consecutivo, etc.) y restricciones `CHECK`.
- Campos auditables (`createdAt`, `updatedAt`, `createdBy`, `updatedBy`) y **soft delete** donde aplica.
- Históricos (correcciones normalizadas) y estrategia de versionado del esquema.
- Estrategia offline y de sincronización (LWW con `updatedAt`, tombstones, cola de sincronización).
- Entregables documentales: `documentacion/Modelo_Prisma_Angel_Vision_v1.0.md` (canónico, con el schema Prisma completo) y `.docx` equivalente. **No se aplica nada al repositorio.**

## Capabilities

### New Capabilities
- `prisma-data-model`: Diseño definitivo del modelo de datos para Prisma/PostgreSQL, consistente con el dominio documentado y la arquitectura offline-first.

### Modified Capabilities
<!-- Ninguna: los cambios sobre specs existentes (business-domain, engine-*) serían de comportamiento en implementación; este cambio es 100% documental de diseño. -->

## Impact

- **Documental (este cambio):** se crean `documentacion/Modelo_Prisma_Angel_Vision_v1.0.md` y `documentacion/Modelo_Prisma_Angel_Vision_v1.0.docx` con las 16 secciones del análisis y el schema Prisma completo.
- **Referencia futura:** `apps/backend/prisma/schema.prisma` (hoy solo un modelo `User` mínimo) será reemplazado en un cambio posterior de implementación; **BREAKING** a nivel de diseño respecto al scaffold actual.
- **Relacionado:** `apps/mobile` (estrategia offline, UUIDs, sincronización) y `services/vision-ai` (resultado_ia, producto_detectado, modelo_ia).
