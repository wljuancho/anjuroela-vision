## Context

See proposal.md - Why. Angel Vision ya cuenta con un documento canónico de dominio (`documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.md`), una especificación `business-domain` con 17 secciones y un modelo ER de 26 tablas (`documentacion/angel_vision.drawio.html`). Los entregables de documentación existentes (dominio y modelo Prisma) siguen el patrón de un Markdown canónico en `documentacion/` más un DOCX equivalente generado por un script Python en `scratch/` (por ejemplo `generar_dominio_docx.py`). El presente cambio replica ese patrón para el catálogo de casos de uso, garantizando consistencia con los entregables previos sin modificar código fuente.

## Goals / Non-Goals

**Goals:**
- Definir la estructura canónica del documento de casos de uso y el formato estándar de 16 atributos por caso de uso.
- Establecer el catálogo mínimo obligatorio (19 casos de uso nombrados) más los complementarios derivados del dominio (Sincronización de Datos, Auditoría y Trazabilidad).
- Garantizar trazabilidad de cada caso de uso con el dominio, el modelo ER, los bounded contexts, servicios, módulos, APIs y pantallas existentes.
- Reproducir el patrón de entregables (Markdown canónico + DOCX vía script en `scratch/`).

**Non-Goals:**
- No especificar implementación técnica de endpoints, handlers, controladores ni lógica de negocio por código.
- No rediseñar el modelo de datos ni el dominio (se preservan las 26 tablas y la máquina de estados).
- No escribir documentación de API (Swagger/OpenAPI), diagramas de secuencia por código ni pruebas.
- No modificar ninguna especificación existente (`business-domain`, engines, etc.).

## Decisions

### D1: Un solo documento canónico y una sola capacidad
Se crea la capacidad `use-cases` (espejo de `business-domain`): un único documento `documentacion/Casos_de_Uso_Angel_Vision_v1.0.md` que consolida el catálogo completo.
- **Racional**: el dominio ya está documentado en un solo artefacto canónico; los casos de uso lo complementan como segundo contrato, evitando fragmentación.
- **Alternativa descartada**: un documento por bounded context — añadía fricción de mantenimiento y rompía la paridad con el entregable de dominio.

### D2: Catálogo agrupado por dominios funcionales
Los casos de uso se organizan en grupos con identificador único (UC-xx) para trazabilidad:
1. **Acceso y Seguridad**: UC-01 Login.
2. **Importación**: UC-02 Carga de Excel, UC-03 Importación de Factura.
3. **Preparación de Validaciones**: UC-04 Listado de Validaciones, UC-05 Asignación de Supervisor.
4. **Validación en Campo**: UC-06 Inicio de Validación, UC-07 Captura de Video, UC-08 Procesamiento IA, UC-09 Detección de Productos, UC-10 Comparación Factura, UC-11 Productos No Registrados, UC-12 Corrección Manual, UC-13 Guardar Consolidado, UC-14 Finalizar Validación, UC-15 Sincronización de Datos.
5. **Información y Gestión**: UC-16 Reportes, UC-17 Dashboard, UC-18 Administración, UC-19 Configuración, UC-20 Entrenamiento IA, UC-21 Auditoría y Trazabilidad.
- **Racional**: los grupos reflejan el flujo de negocio de extremo a extremo (importar → validar → consolidar → gestionar), lo que facilita lectura y trazabilidad con el flujo completo del dominio.
- **Alternativa descartada**: orden alfabético plano — ocultaba la secuencia real del proceso.

### D3: Terminología "Factura" mapeada al dominio
"Importación de Factura" y "Comparación Factura" se documentan sobre la **devolución** del ERP (importada vía Excel), ya que el modelo ER no define una entidad `factura`; la "factura" del usuario corresponde al documento de devolución del ERP con sus `detalle_devolucion`.
- **Racional**: mantiene la consistencia exigida con el ER y el dominio sin renombrar la necesidad del negocio.
- **Riesgo mitigado**: el documento incluye una nota de equivalencia terminológica (Factura ⇄ Devolución del ERP).

### D4: Formato estándar de 16 atributos por caso de uso
Cada caso de uso usa una plantilla fija: Objetivo, Actor principal, Actores secundarios, Precondiciones, Postcondiciones, Flujo principal, Flujos alternativos, Errores, Reglas de negocio, Eventos generados, Tablas involucradas, Servicios involucrados, Módulos involucrados, API involucrada, Pantallas involucradas y Respuesta esperada. Los atributos técnicos (servicios, módulos, API, pantallas, tablas) se expresan en términos de los componentes ya existentes del sistema.
- **Racional**: 16 campos homogéneos hacen el catálogo verificable y comparable caso a caso.
- **Nota**: los campos técnicos usan la nomenclatura de los specs de engines y del scaffolding (NestJS, React, Flutter, microservicio IA) sin introducir nombres nuevos.

### D5: Trazabilidad a través de los eventos y tablas existentes
Los "Eventos generados" por cada caso de uso reutilizan los eventos de dominio documentados (p. ej. validación iniciada, sesión iniciada/finalizada, video guardado, consolidado generado, corrección registrada, validación finalizada, sincronizada) y se persisten en la tabla `evento`. "Tablas involucradas" referencia únicamente las 26 tablas del ER.
- **Racional**: la auditoría y la trazabilidad se apoyan en el modelo existente; no se introducen tablas ni eventos nuevos.
- **Alternativa descartada**: ampliar el ER — contradiría el requisito de consistencia.

### D6: Diagramas Mermaid por grupo
El documento incluye un `flowchart` general del sistema y un diagrama de flujo por grupo de casos de uso; se reutiliza la máquina de estados (Pendiente → En validación → Procesando → Finalizada → Sincronizada) cuando el caso de uso la requiera.
- **Racional**: Mermaid no soporta diagramas UML de casos de uso nativos; el `flowchart` es el equivalente renderizable en los visores usados para el documento de dominio.

### D7: Generación del DOCX con script en `scratch/`
Se crea `scratch/generar_casos_uso_docx.py` siguiendo el patrón de `generar_dominio_docx.py`: contenido estructurado espejo del Markdown, con h1/h2/h3, párrafos, viñetas, tablas y bloques de código para Mermaid.
- **Racional**: garantiza paridad Markdown/DOCX y consistencia visual con los entregables previos.
- **Alternativa descartada**: pandoc — no presente en el entorno; se reutiliza python-docx ya usado.

## Risks / Trade-offs

- **Extensión del documento** (21 casos de uso × 16 atributos) → Mitigación: plantilla fija, agrupación por dominios y tablas para los campos técnicos en lugar de prosa redundante.
- **Desincronización con los entregables futuros** (arquitectura funcional IA, modelo Prisma) → Mitigación: cada caso de uso referencia componentes existentes; al implementarse, se valida contra los specs y el ER.
- **Ambigüedad terminológica "Factura"** → Mitigación: nota de equivalencia Factura ⇄ Devolución del ERP al inicio del documento.
- **Inconsistencia entre Markdown y DOCX** → Mitigación: el script lee el contenido estructurado espejo del Markdown; se verifica sección a sección al generar.

## Migration Plan

Cambio de solo documentación: no requiere despliegue ni rollback de infraestructura. El entregable se publica en `documentacion/` como artefacto de referencia; cualquier corrección posterior se hace editando el Markdown canónico y regenerando el DOCX.

## Open Questions

- Ninguna que bloquee la implementación. La equivalencia Factura ⇄ Devolución del ERP y la nomenclatura técnica se resuelven en el propio documento según la convención establecida.
