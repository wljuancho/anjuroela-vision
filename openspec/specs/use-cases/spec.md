## Purpose

Especifica el documento canónico de casos de uso de Angel Vision: estructura, formato estándar de 16 atributos por caso de uso, catálogo mínimo obligatorio, actores, diagramas y entregables (Markdown y DOCX), consistente con el dominio del negocio y el modelo ER existente.

## Requirements

### Requirement: Propósito del documento
El documento SHALL declarar su propósito: definir de forma canónica y completa todos los casos de uso de Angel Vision para la validación de devoluciones de mercancía asistida por visión artificial, sirviendo como contrato para desarrollo, pruebas y alineación con stakeholders, sin reemplazar al ERP y sin tomar decisiones finales.

#### Scenario: Se declara el propósito
- **WHEN** un lector abre la sección "Propósito y alcance" del documento
- **THEN** SHALL encontrar una descripción del propósito del documento, el alcance cubierto (todos los casos de uso del sistema) y la aclaración de que la decisión final es humana

### Requirement: Actores del sistema
El documento SHALL definir los actores del sistema consistentes con el dominio: Operador ERP (carga el Excel de devoluciones), Supervisor (valida físicamente con la app móvil y decide), Administrador (gestiona usuarios, configuración, estadísticas y entrenamiento) y los actores no humanos Sistema y Microservicio IA (sugiere y genera evidencia, nunca decide).

#### Scenario: Actores listados y descritos
- **WHEN** un lector revisa la sección "Actores del sistema"
- **THEN** SHALL encontrar cada actor con su rol y responsabilidades descritas

### Requirement: Estructura del documento
El documento SHALL incluir: portada con metadatos (título, versión, estado, fuentes, fecha), tabla de contenido, sección de actores, agrupación del catálogo de casos de uso, formato estándar por caso de uso, diagramas y trazabilidad con el dominio y el modelo ER.

#### Scenario: Secciones presentes
- **WHEN** un lector revisa el documento completo
- **THEN** SHALL encontrar todas las secciones de la estructura definida

### Requirement: Formato estándar por caso de uso
Cada caso de uso SHALL documentarse con los 16 atributos: Objetivo, Actor principal, Actores secundarios, Precondiciones, Postcondiciones, Flujo principal, Flujos alternativos, Errores, Reglas de negocio, Eventos generados, Tablas involucradas, Servicios involucrados, Módulos involucrados, API involucrada, Pantallas involucradas y Respuesta esperada.

#### Scenario: Atributos completos por caso de uso
- **WHEN** un lector revisa cualquier caso de uso del catálogo
- **THEN** SHALL encontrar los 16 atributos definidos sin omitir ninguno

### Requirement: Catálogo mínimo de casos de uso
El documento SHALL cubrir como mínimo los casos de uso: Login, Carga de Excel, Importación de Factura, Listado de Validaciones, Asignación de Supervisor, Inicio de Validación, Captura de Video, Procesamiento IA, Detección de Productos, Comparación Factura, Productos No Registrados, Corrección Manual, Finalizar Validación, Guardar Consolidado, Reportes, Dashboard, Administración, Configuración y Entrenamiento IA. El caso de uso Captura de Video SHALL documentar que la cámara graba en tiempo real mientras la IA analiza, los reintentos de grabación y el video oficial único al finalizar.

#### Scenario: Casos de uso obligatorios presentes
- **WHEN** un lector revisa el catálogo de casos de uso
- **THEN** SHALL encontrar cada caso de uso de la lista mínima documentado con su formato estándar

#### Scenario: Captura de Video con reintentos y video oficial
- **WHEN** un lector revisa el caso de uso Captura de Video
- **THEN** SHALL encontrar que el supervisor puede iniciar, detener y volver a grabar en varios intentos temporales, que la IA analiza en tiempo real mientras se graba y que al finalizar la validación solo se conserva un video oficial

### Requirement: Casos de uso complementarios
El documento SHALL incluir como complemento los casos de uso derivados del dominio: Sincronización de Datos (operación sin conexión con sincronización posterior) y Auditoría y Trazabilidad (registro de eventos de dominio).

#### Scenario: Casos de uso complementarios presentes
- **WHEN** un lector revisa el catálogo
- **THEN** SHALL encontrar los casos de uso de Sincronización de Datos y Auditoría y Trazabilidad documentados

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

### Requirement: Consistencia con el dominio y el modelo ER
El documento SHALL ser consistente con el dominio documentado (`documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.md`) y con el modelo ER de 26 tablas (`documentacion/angel_vision.drawio.html`): SHALL no inventar entidades, servicios ni tablas que contradigan los existentes.

#### Scenario: Tablas referenciadas coherentes
- **WHEN** un lector revisa el atributo "Tablas involucradas" de cada caso de uso
- **THEN** SHALL encontrar solo tablas pertenecientes al modelo ER existente (usuario, rol, permisos, rol_permiso, categoria, producto, referencia, presentacion, unidad_medida, vehiculo, devolucion, detalle_devolucion, validacion, sesion_validacion, video, resultado_ia, producto_detectado, consolidado, detalle_consolidado, producto_no_registrado, zona_conteo, historial_correcion, evento, modelo_ia, entrenamiento, imagen_entrenamiento)

### Requirement: Diagramas del documento
El documento SHALL incluir diagramas Mermaid: un diagrama general de flujo del sistema (flowchart) y al menos un diagrama por agrupación de casos de uso, además de la máquina de estados de la validación cuando corresponda.

#### Scenario: Diagramas renderizables
- **WHEN** un lector abre el documento en un visor compatible con Mermaid
- **THEN** SHALL encontrar los diagramas de flujo y de estados correctamente definidos

### Requirement: Entregable Markdown canónico
El sistema SHALL entregar el documento en `documentacion/Casos_de_Uso_Angel_Vision_v1.0.md` con el catálogo completo de casos de uso, sin modificar ningún archivo existente del repositorio.

#### Scenario: Documento creado sin tocar archivos existentes
- **WHEN** el cambio se implementa
- **THEN** SHALL existir el archivo Markdown con todas las secciones y no SHALL haberse modificado ningún archivo preexistente

### Requirement: Entregable DOCX equivalente
El sistema SHALL entregar además una versión `documentacion/Casos_de_Uso_Angel_Vision_v1.0.docx` con contenido equivalente al Markdown (mismas secciones, títulos, tablas y viñetas), generada mediante un script auxiliar en `scratch/`.

#### Scenario: DOCX generado
- **WHEN** la implementación del cambio finaliza
- **THEN** SHALL existir el archivo `.docx` con las mismas secciones que el Markdown canónico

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
