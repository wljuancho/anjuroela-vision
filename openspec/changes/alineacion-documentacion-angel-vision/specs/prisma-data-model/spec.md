## MODIFIED Requirements

### Requirement: Reglas de negocio preservadas
El diseño SHALL respetar las reglas de negocio documentadas: la IA solo sugiere y no modifica datos finales, el supervisor tiene la decisión final, una devolución pertenece a un vehículo, solo un video oficial por sesión (los intentos temporales de grabación no se persisten como videos oficiales) y toda modificación queda auditada.

#### Scenario: Diseño consistente con el dominio
- **WHEN** se valida el diseño contra la documentación del dominio
- **THEN** SHALL no existir contradicciones con las reglas de negocio del dominio documentado

#### Scenario: Un solo video oficial por sesión
- **WHEN** se revisa el modelo de la entidad `video`
- **THEN** SHALL garantizarse como máximo un video oficial por sesión y SHALL no existir una relación que permita persistir múltiples videos oficiales por sesión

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

## ADDED Requirements

### Requirement: Entidad video coherente con la regla del video oficial
El diseño de la entidad `video` SHALL reflejar que una sesión de validación conserva como máximo un video oficial: la relación SHALL ser de uno a uno (o de muchos a uno con unicidad sobre la sesión) y SHALL no modelarse un listado de videos oficiales por sesión; los intentos temporales de grabación no requieren una tabla propia de videos y se consideran artefactos locales temporales del dispositivo; si el modelo actual ya garantiza esta regla, SHALL no añadirse complejidad innecesaria.

#### Scenario: Unicidad del video por sesión
- **WHEN** se revisa la entidad `video`
- **THEN** SHALL existir una restricción de unicidad que impida que una sesión tenga más de un video oficial

#### Scenario: Sin tablas innecesarias para intentos
- **WHEN** se revisa si los intentos temporales de grabación requieren persistencia
- **THEN** SHALL no agregarse entidades o campos solo para representar intentos temporales si la regla se cumple con el video oficial único y los artefactos locales temporales
