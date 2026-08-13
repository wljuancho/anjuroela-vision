## MODIFIED Requirements

### Requirement: Catálogo mínimo de casos de uso
El documento SHALL cubrir como mínimo los casos de uso: Login, Carga de Excel, Importación de Factura, Listado de Validaciones, Asignación de Supervisor, Inicio de Validación, Captura de Video, Procesamiento IA, Detección de Productos, Comparación Factura, Productos No Registrados, Corrección Manual, Finalizar Validación, Guardar Consolidado, Reportes, Dashboard, Administración, Configuración y Entrenamiento IA. El caso de uso Captura de Video SHALL documentar que la cámara graba en tiempo real mientras la IA analiza, los reintentos de grabación y el video oficial único al finalizar.

#### Scenario: Casos de uso obligatorios presentes
- **WHEN** un lector revisa el catálogo de casos de uso
- **THEN** SHALL encontrar cada caso de uso de la lista mínima documentado con su formato estándar

#### Scenario: Captura de Video con reintentos y video oficial
- **WHEN** un lector revisa el caso de uso Captura de Video
- **THEN** SHALL encontrar que el supervisor puede iniciar, detener y volver a grabar en varios intentos temporales, que la IA analiza en tiempo real mientras se graba y que al finalizar la validación solo se conserva un video oficial

### Requirement: Decisión final del supervisor
En todo caso de uso SHALL preservarse la regla del dominio: la IA detecta, compara y sugiere, pero nunca modifica los datos finales de la devolución ni decide el consolidado; toda decisión final sobre el consolidado corresponde al supervisor, y los casos de uso SHALL distinguir el resultado temporal de IA del consolidado final.

#### Scenario: La IA solo sugiere
- **WHEN** un lector revisa los casos de uso de Procesamiento IA, Detección de Productos, Comparación Factura y Productos No Registrados
- **THEN** SHALL encontrar que la IA genera evidencia y sugerencias y que cualquier cambio al consolidado requiere confirmación del supervisor

#### Scenario: La IA nunca decide
- **WHEN** un lector revisa cualquier caso de uso del catálogo
- **THEN** SHALL no encontrar ninguna afirmación de que la IA aprueba cantidades, finaliza validaciones o sustituye la decisión del supervisor

#### Scenario: Resultado temporal vs consolidado final
- **WHEN** un lector revisa los casos de uso de Guardar Consolidado y Finalizar Validación
- **THEN** SHALL encontrar separados el resultado temporal generado por la IA y el consolidado final aprobado por el supervisor, con la corrección auditada en el historial

## ADDED Requirements

### Requirement: Reintentos de grabación y video oficial en casos de uso
El caso de uso Captura de Video SHALL documentar que durante la sesión el supervisor puede realizar varios intentos temporales de grabación; los intentos no seleccionados no se convierten en videos oficiales; al finalizar la validación se conserva únicamente el video oficial elegido como evidencia de la sesión.

#### Scenario: Reintento dentro de la sesión
- **WHEN** el supervisor detiene y vuelve a grabar en una sesión
- **THEN** SHALL documentarse que el intento anterior queda como archivo temporal y no se registra como video oficial de la sesión

#### Scenario: Un solo video oficial final
- **WHEN** el caso de uso Captura de Video finaliza
- **THEN** SHALL documentarse que la sesión queda asociada a un único video oficial y que no pueden persistir varios videos oficiales por sesión

### Requirement: Resultado temporal de IA y consolidado final en casos de uso
El documento SHALL separar en los casos de uso de la validación el resultado temporal de IA (detecciones, conteos, comparación y sugerencias) del consolidado final (cantidades aprobadas por el supervisor): la IA produce y conserva su resultado temporal; el supervisor revisa, corrige y aprueba; el sistema registra el historial de corrección y conserva la trazabilidad.

#### Scenario: Revisión previa a la finalización
- **WHEN** el supervisor revisa el resultado temporal de la IA antes de finalizar
- **THEN** SHALL encontrarse que puede modificar pacas, unidades, referencias, productos encontrados y productos no esperados, y que dicha modificación queda registrada

#### Scenario: Corrección auditada
- **WHEN** el supervisor corrige cantidades respecto al resultado de la IA
- **THEN** SHALL documentarse el registro en el historial de corrección y la auditoría del cambio

### Requirement: Offline-first en los casos de uso
El caso de uso Sincronización de Datos SHALL documentar el funcionamiento sin conexión: la app móvil conserva la sesión, resultados temporales, detecciones, conteos y eventos pendientes sin conexión; al recuperar la conexión se sincroniza y SHALL preservarse que la sincronización no sobrescribe la decisión final del supervisor.

#### Scenario: Operación sin conexión
- **WHEN** el dispositivo queda sin Internet durante una validación
- **THEN** SHALL documentarse que la validación continúa y los datos se sincronizan al recuperar la conexión

#### Scenario: La sincronización no sobrescribe lo aprobado
- **WHEN** se sincronizan datos tras operar sin conexión
- **THEN** SHALL documentarse que la IA no sobrescribe un consolidado ya aprobado por el supervisor y que el conflicto queda registrado
