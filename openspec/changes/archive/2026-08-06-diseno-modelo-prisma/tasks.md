## 1. Lectura y análisis de fuentes

- [x] 1.1 Extraer del modelo `documentacion/angel_vision.drawio.html` las 26 tablas con sus columnas, tipos, PK y FK (fuente de verdad del ER)
- [x] 1.2 Releer el dominio documentado (`documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.md`) para preservar las reglas de negocio y el lenguaje ubicuo en el diseño
- [x] 1.3 Revisar el scaffold `apps/backend/prisma/schema.prisma` y las dependencias del backend (Prisma 5, PostgreSQL) como contexto de la futura aplicación

## 2. Redacción del documento Markdown canónico

- [x] 2.1 Crear `documentacion/Modelo_Prisma_Angel_Vision_v1.0.md` con encabezado, versión, estado y tabla de fuentes
- [x] 2.2 Redactar la sección 1: Revisión completa del modelo entidad-relación (las 26 tablas, hallazgos, análisis 3FN)
- [x] 2.3 Redactar la sección 2: Entidades faltantes (Dispositivo, Sincronizacion, UsuarioRol, RefreshToken, Configuracion) con justificación
- [x] 2.4 Redactar la sección 3: Relaciones nuevas y corregidas (M:N usuario-rol, FKs de zona/usuario, snapshot de modelo en resultado_ia)
- [x] 2.5 Redactar la sección 4: Índices necesarios (sobre FKs y consultas frecuentes)
- [x] 2.6 Redactar la sección 5: Restricciones de integridad (rangos, coherencia de fechas; declaradas en SQL de migración)
- [x] 2.7 Redactar la sección 6: Claves únicas (correo, código de referencia, placa, consecutivo, nombres de catálogos)
- [x] 2.8 Redactar la sección 7: Enumeraciones (todos los estados del dominio como enums Prisma)
- [x] 2.9 Redactar la sección 8: Campos auditables (createdAt/updatedAt/createdBy/updatedBy)
- [x] 2.10 Redactar la sección 9: Soft delete (deletedAt en entidades maestras, índice filtrado)
- [x] 2.11 Redactar la sección 10: Históricos (correcciones normalizadas por pacas/unidades con usuario y motivo)
- [x] 2.12 Redactar la sección 11: Estrategia de versionado del esquema (migraciones Prisma y versión consultable)
- [x] 2.13 Redactar la sección 12: Estrategia offline (CUIDs, timestamps en cliente, entidades locales del móvil)
- [x] 2.14 Redactar la sección 13: Estrategia de sincronización (cola Sincronizacion, tombstones, LWW, confirmación de conflictos)
- [x] 2.15 Redactar la sección 14: Modelo Prisma completo (schema con enums y ~30 modelos, embebido en bloque de código)
- [x] 2.16 Redactar la sección 15: Explicación de cada tabla del modelo definitivo
- [x] 2.17 Redactar la sección 16: Justificación técnica (decisiones D1-D10 y alternativas descartadas)
- [x] 2.18 Verificar el `.md`: 16 secciones completas, sin placeholders, y el schema Prisma conceptualmente válido

## 3. Generación del documento DOCX

- [x] 3.1 Verificar que `python-docx` esté disponible en el entorno de desarrollo (sin modificar `requirements.txt`)
- [x] 3.2 Crear `scratch/generar_modelo_prisma_docx.py` que genere el `.docx` con las mismas 16 secciones (títulos, tablas, viñetas, bloques de código del schema)
- [x] 3.3 Ejecutar el script y confirmar la creación de `documentacion/Modelo_Prisma_Angel_Vision_v1.0.docx`
- [x] 3.4 Verificar la paridad de secciones entre el `.md` y el `.docx` (16 secciones equivalentes)

## 4. Verificación y validación

- [x] 4.1 Confirmar consistencia con el modelo ER de 26 tablas (todas cubiertas, sin entidades contradictorias)
- [x] 4.2 Confirmar consistencia con las reglas de negocio del dominio documentado
- [x] 4.3 Confirmar que no se modificó ningún archivo existente (solo se agregaron los 2 documentos y el script)
- [x] 4.4 Ejecutar `openspec validate --changes diseno-modelo-prisma` y confirmar que pasa
