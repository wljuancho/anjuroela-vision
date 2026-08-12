## Purpose

Especifica el documento canónico de casos de uso de Angel Vision: estructura, formato estándar de 16 atributos por caso de uso, catálogo mínimo obligatorio, actores, diagramas y entregables (Markdown y DOCX), consistente con el dominio del negocio y el modelo ER existente.

## ADDED Requirements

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
El documento SHALL cubrir como mínimo los casos de uso: Login, Carga de Excel, Importación de Factura, Listado de Validaciones, Asignación de Supervisor, Inicio de Validación, Captura de Video, Procesamiento IA, Detección de Productos, Comparación Factura, Productos No Registrados, Corrección Manual, Finalizar Validación, Guardar Consolidado, Reportes, Dashboard, Administración, Configuración y Entrenamiento IA.

#### Scenario: Casos de uso obligatorios presentes
- **WHEN** un lector revisa el catálogo de casos de uso
- **THEN** SHALL encontrar cada caso de uso de la lista mínima documentado con su formato estándar

### Requirement: Casos de uso complementarios
El documento SHALL incluir como complemento los casos de uso derivados del dominio: Sincronización de Datos (operación sin conexión con sincronización posterior) y Auditoría y Trazabilidad (registro de eventos de dominio).

#### Scenario: Casos de uso complementarios presentes
- **WHEN** un lector revisa el catálogo
- **THEN** SHALL encontrar los casos de uso de Sincronización de Datos y Auditoría y Trazabilidad documentados

### Requirement: Decisión final del supervisor
En todo caso de uso SHALL preservarse la regla del dominio: la IA detecta, compara y sugiere, pero nunca modifica los datos finales de la devolución; toda decisión final sobre el consolidado corresponde al supervisor.

#### Scenario: La IA solo sugiere
- **WHEN** un lector revisa los casos de uso de Procesamiento IA, Detección de Productos, Comparación Factura y Productos No Registrados
- **THEN** SHALL encontrar que la IA genera evidencia y sugerencias y que cualquier cambio al consolidado requiere confirmación del supervisor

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
