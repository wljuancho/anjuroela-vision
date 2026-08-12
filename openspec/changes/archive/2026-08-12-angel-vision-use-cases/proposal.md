## Why

Angel Vision carece de un catálogo formal y completo de casos de uso. El sistema ya cuenta con backend (NestJS), frontend (React), aplicación móvil (Flutter) y microservicio de IA, pero el comportamiento del sistema frente al negocio (validación de devoluciones asistida por visión artificial) no está especificado de forma canónica y unificada. Sin ese contrato, el desarrollo, las pruebas y la alineación con los stakeholders quedan expuestos a interpretaciones divergentes sobre qué hace el sistema, quién decide y cómo se comporta ante cada flujo.

## What Changes

- Se introduce la capacidad `use-cases`: un documento canónico que define **todos los casos de uso** de Angel Vision con un formato estándar de 16 atributos por caso de uso.
- Se documentan como mínimo los casos de uso: Login, Carga de Excel, Importación de Factura, Listado de Validaciones, Asignación de Supervisor, Inicio de Validación, Captura de Video, Procesamiento IA, Detección de Productos, Comparación Factura, Productos No Registrados, Corrección Manual, Finalizar Validación, Guardar Consolidado, Reportes, Dashboard, Administración, Configuración y Entrenamiento IA.
- Se complementa el catálogo mínimo con casos de uso derivados del dominio documentado: Sincronización de Datos (operación offline) y Auditoría y Trazabilidad.
- Cada caso de uso define: objetivo, actor principal, actores secundarios, precondiciones, postcondiciones, flujo principal, flujos alternativos, errores, reglas de negocio, eventos generados, tablas involucradas, servicios involucrados, módulos involucrados, API involucrada, pantallas involucradas y respuesta esperada.
- Se entrega el documento en `documentacion/Casos_de_Uso_Angel_Vision_v1.0.md` (canónico) y `documentacion/Casos_de_Uso_Angel_Vision_v1.0.docx` (equivalente), siguiendo el patrón de los entregables de dominio existentes.

## Capabilities

### New Capabilities
- `use-cases`: especifica el documento canónico de casos de uso de Angel Vision: estructura, formato estándar por caso de uso, catálogo mínimo obligatorio, actores, diagramas, consistencia con el dominio/ER y entregables (Markdown y DOCX).

### Modified Capabilities
<!-- No se modifican capacidades existentes: se añade la documentación de casos de uso sin cambiar los requerimientos del dominio, de los engines ni del modelo de datos. -->

## Impact

- **Solo documentación**: no se modifica código fuente de backend, frontend, Flutter ni del microservicio de IA.
- Consistente con el documento de dominio existente (`documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.md`), con la especificación `business-domain` y con el modelo ER de 26 tablas (`documentacion/angel_vision.drawio.html`).
- Se añade un script auxiliar en `scratch/` (patrón `generar_dominio_docx.py`) para generar el DOCX.
- Auditoría y trazabilidad se sustentan en la tabla `evento` del modelo ER existente; no se introducen entidades nuevas.
