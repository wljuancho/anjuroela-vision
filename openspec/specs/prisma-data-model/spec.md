## Purpose

Define el modelo de datos definitivo para Prisma/PostgreSQL de Angel Vision: un esquema completo, normalizado a 3FN, con UUIDs, enums, índices, unicidad, auditoría, soft delete y estrategias de versionado/offline/sincronización, consistente con el dominio del negocio documentado y sin modificar ningún archivo del repositorio.

## ADDED Requirements

### Requirement: Modelo completo consistente con el ER existente
El diseño SHALL cubrir las 26 entidades del modelo entidad-relación existente (`documentacion/angel_vision.drawio.html`) sin omitir ninguna ni inventar entidades que contradigan el dominio del negocio documentado.

#### Scenario: Cobertura de las 26 tablas
- **WHEN** se valida el diseño contra el ER de 26 tablas
- **THEN** SHALL existir una entidad por cada tabla del ER y ninguna contradicción con el dominio

### Requirement: Normalización a 3FN
El diseño SHALL normalizar el modelo hasta la tercera forma normal cuando sea posible, eliminando atributos duplicados, dependencias transitivas y campos redundantes (por ejemplo, `resultado_ia` sin repetir los datos del modelo, `video` sin duplicar la duración).

#### Scenario: Redundancias eliminadas
- **WHEN** se revisan los campos de cada entidad
- **THEN** SHALL no existir atributos duplicados ni campos que dependan transitivamente de la clave primaria

### Requirement: Entidades faltantes añadidas
El diseño SHALL añadir las entidades que el dominio y la arquitectura requieren y que el ER no modela: identidad de dispositivos móviles, cola de sincronización, relación usuario-rol muchos-a-muchos, tokens de refresco y configuración del sistema, cada una con su justificación.

#### Scenario: Entidades nuevas justificadas
- **WHEN** se revisan las entidades añadidas al modelo
- **THEN** SHALL existir un modelo para dispositivos, sincronización, roles múltiples por usuario, sesión/token y configuración, con la justificación técnica de cada una

### Requirement: Relaciones corregidas
El diseño SHALL corregir las relaciones del ER: los campos de texto libre que representan entidades (usuario en `entrenamiento` e `historial_correcion`, zona en `producto_detectado`) SHALL convertirse en claves foráneas, y la relación `usuario`-`rol` SHALL soportar varios roles por usuario.

#### Scenario: FKs en lugar de texto libre
- **WHEN** se revisan los campos de usuario y zona
- **THEN** SHALL ser claves foráneas referenciando `usuario` y `zona_conteo` respectivamente, y `usuario_rol` SHALL permitir N roles por usuario

### Requirement: Identificadores UUID para operación offline
El diseño SHALL usar identificadores UUID (CUID) como claves primarias en todas las entidades para permitir la generación de IDs en el cliente sin conexión, en lugar de claves autoincrementales.

#### Scenario: Sin autoincrementos
- **WHEN** se revisan las claves primarias del modelo
- **THEN** SHALL ser de tipo CUID y no SHALL existir ninguna columna `serial`/`autoincrement` usada como identidad

### Requirement: Enumeraciones del dominio
El diseño SHALL modelar todos los estados del dominio como enumeraciones de Prisma (estado de devolución/validación, estado de sesión, estado de consolidado, estado de usuario, tipo y estado de detección, estado de modelo IA, tipo de evento y estado de sincronización).

#### Scenario: Estados tipados
- **WHEN** se revisan las columnas de estado del modelo
- **THEN** SHALL estar tipadas con enums de Prisma y no SHALL existir estados como texto libre

### Requirement: Índices y claves únicas
El diseño SHALL declarar índices sobre todas las claves foráneas y columnas de consulta frecuente, y claves únicas sobre las columnas de negocio con identidad propia (correo de usuario, código de referencia, placa de vehículo, consecutivo de devolución, nombre de rol, nombre de permiso, nombre de unidad de medida, nombre de presentación, categoría).

#### Scenario: Índices y unicidad declarados
- **WHEN** se revisa el schema Prisma
- **THEN** SHALL existir `@@index` sobre cada FK y `@unique`/`@@unique` sobre cada columna de negocio única

### Requirement: Restricciones de integridad
El diseño SHALL incluir restricciones de integridad: cantidades y confianzas no negativas, niveles de confianza en el rango 0-1, coordenadas de bbox no negativas, y fechas coherentes (fecha de fin posterior o igual al inicio).

#### Scenario: Restricciones CHECK aplicadas
- **WHEN** se revisan los campos numéricos y de fechas
- **THEN** SHALL declararse restricciones `CHECK` para los rangos válidos y las coherencias de fechas

### Requirement: Auditoría y soft delete
El diseño SHALL incluir campos auditables (`createdAt`, `updatedAt`, `createdBy`, `updatedBy`) en las entidades mutables, y soporte de soft delete (`deletedAt`) en catálogos y entidades maestras (usuario, producto, referencia, presentación, unidad de medida, categoría, vehículo, modelo IA).

#### Scenario: Trazabilidad y borrado lógico
- **WHEN** se revisan las entidades mutables y de catálogo
- **THEN** SHALL existir auditoría de creación/modificación y SHALL existir `deletedAt` para las entidades maestras sin borrado físico destructivo

### Requirement: Históricos de correcciones
El diseño SHALL registrar el histórico de correcciones del supervisor de forma normalizada, con la cantidad original y modificada diferenciadas por pacas y unidades, el usuario que corrige y el motivo.

#### Scenario: Correcciones auditadas
- **WHEN** se revisa el modelo de correcciones
- **THEN** SHALL existir una entidad que registre usuario, motivo, fecha y cantidades originales/modificadas por pacas y unidades

### Requirement: Estrategia de versionado del esquema
El diseño SHALL definir la estrategia de versionado del esquema de base de datos, incluyendo el mecanismo de migraciones y una referencia de versión de esquema consultable por los clientes para detectar incompatibilidades.

#### Scenario: Versión de esquema consultable
- **WHEN** se revisa la estrategia de versionado
- **THEN** SHALL describir cómo se versionan las migraciones y cómo un cliente consulta la versión mínima compatible

### Requirement: Estrategia offline-first
El diseño SHALL soportar el funcionamiento sin conexión: generación de IDs y timestamps en el cliente, entidades locales del móvil y publicación diferida de operaciones pendientes. Los artefactos locales temporales de la sesión (detecciones, conteos, eventos y los intentos de grabación del video) pueden residir en el dispositivo mientras la sesión esté activa y SHALL seguir la regla de que solo el video oficial se sincroniza como evidencia final.

#### Scenario: Operación sin conexión
- **WHEN** se revisa la estrategia offline
- **THEN** SHALL permitir crear y modificar registros sin conexión usando IDs y timestamps generados en el cliente

#### Scenario: Intentos de video como artefactos locales temporales
- **WHEN** se revisa el manejo local de los intentos de grabación
- **THEN** SHALL documentarse que los intentos temporales residen localmente durante la sesión y que no se convierten en videos oficiales persistidos

### Requirement: Estrategia de sincronización
El diseño SHALL definir el mecanismo de sincronización cliente-servidor: cola de operaciones pendientes, tombstones para borrados, resolución de conflictos por último valor con `updatedAt` y confirmación del supervisor ante conflictos de cantidades. La sincronización SHALL no sobrescribir la decisión final del supervisor y SHALL conservar la trazabilidad del conflicto.

#### Scenario: Sincronización con resolución de conflictos
- **WHEN** se revisa la estrategia de sincronización
- **THEN** SHALL describir la cola de sincronización, los tombstones y la política de resolución de conflictos sin pérdida de información del supervisor

#### Scenario: No sobrescribe la decisión humana
- **WHEN** se sincroniza un consolidado ya aprobado por el supervisor con datos locales de la IA
- **THEN** SHALL resolverse que la IA no sobrescribe la decisión final del supervisor y que el conflicto queda registrado con trazabilidad

### Requirement: Entregable Markdown canónico
El cambio SHALL entregar el diseño completo en `documentacion/Modelo_Prisma_Angel_Vision_v1.0.md`, con las 16 secciones del análisis (revisión del ER, entidades faltantes, relaciones, índices, restricciones, claves únicas, enums, auditoría, soft delete, históricos, versionado, offline, sincronización, modelo Prisma completo, explicación de tablas y justificación técnica), sin modificar ningún archivo existente del repositorio.

#### Scenario: Documento entregado sin tocar archivos existentes
- **WHEN** el cambio se implementa
- **THEN** SHALL existir el archivo Markdown con las 16 secciones y el schema Prisma completo, y no SHALL haberse modificado ningún archivo preexistente

### Requirement: Entregable DOCX equivalente
El cambio SHALL entregar además una versión `documentacion/Modelo_Prisma_Angel_Vision_v1.0.docx` con contenido equivalente al Markdown, generada mediante un script auxiliar en `scratch/`.

#### Scenario: DOCX generado
- **WHEN** la implementación del cambio finaliza
- **THEN** SHALL existir el archivo `.docx` con el mismo contenido que el Markdown canónico

### Requirement: Reglas de negocio preservadas
El diseño SHALL respetar las reglas de negocio documentadas: la IA solo sugiere y no modifica datos finales, el supervisor tiene la decisión final, una devolución pertenece a un vehículo, solo un video oficial por sesión (los intentos temporales de grabación no se persisten como videos oficiales) y toda modificación queda auditada.

#### Scenario: Diseño consistente con el dominio
- **WHEN** se valida el diseño contra la documentación del dominio
- **THEN** SHALL no existir contradicciones con las reglas de negocio del dominio documentado

#### Scenario: Un solo video oficial por sesión
- **WHEN** se revisa el modelo de la entidad `video`
- **THEN** SHALL garantizarse como máximo un video oficial por sesión y SHALL no existir una relación que permita persistir múltiples videos oficiales por sesión

### Requirement: Sin implementación en el repositorio
El cambio SHALL ser estrictamente documental: no SHALL modificar `apps/backend/prisma/schema.prisma`, no SHALL ejecutar migraciones ni generar el cliente Prisma.

#### Scenario: Solo documentación
- **WHEN** finaliza la implementación del cambio
- **THEN** SHALL solo existir los entregables de documentación y el script generador, sin cambios en el código del repositorio

### Requirement: Entidad video coherente con la regla del video oficial
El diseño de la entidad `video` SHALL reflejar que una sesión de validación conserva como máximo un video oficial: la relación SHALL ser de uno a uno (o de muchos a uno con unicidad sobre la sesión) y SHALL no modelarse un listado de videos oficiales por sesión; los intentos temporales de grabación no requieren una tabla propia de videos y se consideran artefactos locales temporales del dispositivo; si el modelo actual ya garantiza esta regla, SHALL no añadirse complejidad innecesaria.

#### Scenario: Unicidad del video por sesión
- **WHEN** se revisa la entidad `video`
- **THEN** SHALL existir una restricción de unicidad que impida que una sesión tenga más de un video oficial

#### Scenario: Sin tablas innecesarias para intentos
- **WHEN** se revisa si los intentos temporales de grabación requieren persistencia
- **THEN** SHALL no agregarse entidades o campos solo para representar intentos temporales si la regla se cumple con el video oficial único y los artefactos locales temporales
