## Purpose

Documentar el dominio del negocio de Angel Vision de forma canónica y única, consolidando el lenguaje ubicuo, los contextos delimitados, agregados, entidades, reglas, estados y responsabilidades IA/Supervisor/Sistema, consistente con el modelo ER existente.

## ADDED Requirements

### Requirement: Objetivo del negocio
El documento SHALL declarar el objetivo del negocio: Angel Vision es un sistema de apoyo para la validación de devoluciones de mercancía mediante visión artificial, que asiste al supervisor sin reemplazar al ERP ni tomar decisiones finales.

#### Scenario: El documento declara el objetivo
- **WHEN** un lector abre la sección "Objetivo del negocio"
- **THEN** SHALL encontrar una descripción del propósito del sistema, de que no reemplaza al ERP y de que la decisión final es humana

### Requirement: Actores del negocio
El documento SHALL identificar los actores del negocio: Operador ERP (carga el Excel de devoluciones), Supervisor (realiza la validación física con la app móvil) y Administrador (consulta estadísticas, videos, auditorías y administra usuarios).

#### Scenario: Se listan los actores
- **WHEN** un lector abre la sección "Actores del negocio"
- **THEN** SHALL encontrar los tres actores con su rol descrito

### Requirement: Responsabilidades por actor
El documento SHALL enumerar las responsabilidades de cada actor del negocio, indicando qué hace cada uno (Operador ERP, Supervisor y Administrador).

#### Scenario: Responsabilidades del supervisor
- **WHEN** un lector revisa las responsabilidades del Supervisor
- **THEN** SHALL encontrar que inicia/finaliza la grabación, recorre el vehículo, revisa y modifica el consolidado y tiene la decisión final

### Requirement: Contextos delimitados
El documento SHALL definir los bounded contexts del dominio, agrupando las entidades del modelo ER existente en contextos coherentes (por ejemplo: Identidad y Acceso, Catálogos, Logística de Devoluciones, Validación de Devoluciones e Inteligencia Artificial).

#### Scenario: Contextos mapeados al ER
- **WHEN** un lector revisa la sección "Contextos delimitados"
- **THEN** SHALL encontrar cada contexto con las tablas del modelo ER existente que le pertenecen, sin introducir entidades nuevas

### Requirement: Agregados
El documento SHALL identificar los agregados del dominio, cada uno con su raíz y sus entidades hijas, derivados del modelo ER existente (por ejemplo: Devolución, Validación, Resultado IA, Usuario).

#### Scenario: Agregado Validación
- **WHEN** un lector revisa los agregados
- **THEN** SHALL encontrar el agregado Validación con su raíz y sus entidades hijas (sesión de validación, video, consolidado, historial de corrección, zona de conteo)

### Requirement: Entidades
El documento SHALL listar las entidades del dominio consistentes con el modelo ER existente de 26 tablas (usuario, rol, permisos, rol_permiso, categoria, producto, Referencia, presentacion, unidad_medida, vehiculo, devolucion, detalle_devolucion, validacion, sesion_validacion, video, resultado_ia, producto_detectado, consolidado, detalle_consolidado, producto_no_registrado, zona_conteo, historial_correcion, evento, modelo_ia, entrenamiento, imagen_entrenamiento), describiendo el propósito de cada una.

#### Scenario: Entidades cubiertas
- **WHEN** un lector revisa la sección "Entidades"
- **THEN** SHALL encontrar descritas todas las entidades del modelo ER existente sin omitir ni inventar ninguna

### Requirement: Objetos valor
El documento SHALL identificar los objetos valor del dominio (atributos sin identidad propia representados por su valor), tales como placa de vehículo, consecutivo de devolución, cantidades (pacas/unidades), estados y referencias de evidencia.

#### Scenario: Objetos valor descritos
- **WHEN** un lector revisa la sección "Objetos valor"
- **THEN** SHALL encontrar los objetos valor del dominio con ejemplos basados en el modelo ER existente

### Requirement: Eventos de dominio
El documento SHALL definir los eventos de dominio relevantes del negocio (por ejemplo: devolución creada, validación iniciada, sesión iniciada/finalizada, video guardado, consolidado generado, corrección registrada, validación finalizada, sincronizada).

#### Scenario: Eventos de validación
- **WHEN** un lector revisa la sección "Eventos de dominio"
- **THEN** SHALL encontrar los eventos del ciclo de vida de una devolución y su validación

### Requirement: Reglas de negocio
El documento SHALL enumerar las reglas de negocio del dominio (una devolución pertenece a un vehículo, proviene exclusivamente del ERP vía Excel, solo un supervisor valida a la vez, el supervisor tiene la última decisión, la IA nunca decide, el sistema funciona offline y sincroniza, el video se conserva como evidencia, solo existe un video oficial, el Excel es temporal).

#### Scenario: Reglas preservadas
- **WHEN** un lector revisa la sección "Reglas de negocio"
- **THEN** SHALL encontrar las reglas provenientes de la documentación existente sin contradicciones entre sí

### Requirement: Casos especiales
El documento SHALL describir los casos especiales del negocio, incluyendo productos no esperados, referencias desconocidas, productos agregables al consolidado, estimaciones controladas con nivel de confianza y funcionamiento sin conexión con sincronización posterior.

#### Scenario: Productos no esperados
- **WHEN** un lector revisa los casos especiales
- **THEN** SHALL encontrar cómo se maneja un producto encontrado que no está en la devolución (puede agregarse al consolidado y requiere confirmación del supervisor)

### Requirement: Flujo completo del negocio
El documento SHALL describir el flujo completo del negocio de extremo a extremo: el ERP exporta el Excel, Angel Vision importa la devolución, el supervisor selecciona y valida, la cámara graba mientras la IA analiza en tiempo real, se guarda el video, se genera el consolidado, el supervisor revisa y ajusta, y se finaliza la validación.

#### Scenario: Flujo detallado
- **WHEN** un lector revisa la sección "Flujo completo del negocio"
- **THEN** SHALL encontrar el flujo paso a paso desde la importación del Excel hasta la validación finalizada

### Requirement: Máquina de estados
El documento SHALL definir la máquina de estados de una devolución o validación: Pendiente → En validación → Procesando → Finalizada → Sincronizada, indicando las transiciones válidas y sus disparadores.

#### Scenario: Transiciones válidas
- **WHEN** un lector revisa la sección "Máquina de estados"
- **THEN** SHALL encontrar los estados y las transiciones permitidas con su disparador

### Requirement: Responsabilidades de la IA
El documento SHALL definir las responsabilidades de la IA: detectar referencias, diferenciar presentaciones, diferenciar pacas y unidades, detectar pacas abiertas, detectar productos no esperados y desconocidos, mantener memoria espacial para evitar doble conteo, guiar al supervisor y generar sugerencias/consolidado. La IA SHALL ser solo sugeridora.

#### Scenario: La IA solo sugiere
- **WHEN** un lector revisa las responsabilidades de la IA
- **THEN** SHALL encontrar que la IA genera evidencia y recomendaciones pero nunca modifica los datos finales de la devolución

### Requirement: Responsabilidades del Supervisor
El documento SHALL definir las responsabilidades del supervisor: seleccionar la devolución, iniciar y finalizar la validación/grabación, recorrer el vehículo guiado por la IA, revisar el consolidado, ajustar cantidades y tomar la decisión final.

#### Scenario: Decisión final humana
- **WHEN** un lector revisa las responsabilidades del supervisor
- **THEN** SHALL encontrar que toda decisión final sobre el consolidado corresponde al supervisor

### Requirement: Responsabilidades del Sistema
El documento SHALL definir las responsabilidades del sistema: importar el Excel del ERP, crear la devolución, conservar el video como evidencia, registrar auditoría de toda modificación, generar el consolidado, mantener la trazabilidad y soportar operación offline con sincronización.

#### Scenario: Evidencia y auditoría
- **WHEN** un lector revisa las responsabilidades del sistema
- **THEN** SHALL encontrar que toda validación queda registrada y respaldada por evidencia en video y que toda modificación queda auditada

### Requirement: Diagrama Mermaid del dominio
El documento SHALL incluir diagramas Mermaid del dominio: un diagrama de entidad-relación basado en el modelo ER existente y una máquina de estados (stateDiagram), además de un diagrama de flujo del negocio.

#### Scenario: Diagramas renderizables
- **WHEN** un lector abre el documento en un visor compatible con Mermaid
- **THEN** SHALL encontrar los diagramas ER, de estados y de flujo del negocio correctamente definidos

### Requirement: Recomendaciones futuras
El documento SHALL incluir una sección de recomendaciones futuras del dominio (por ejemplo: reconocimiento de nuevas referencias, mejora continua con entrenamiento supervisado, detección de daños, optimización del recorrido, integración formal con el ERP).

#### Scenario: Recomendaciones presentes
- **WHEN** un lector revisa la última sección del documento
- **THEN** SHALL encontrar recomendaciones accionables de evolución del dominio

### Requirement: Entregable Markdown canónico
El sistema SHALL entregar el documento en `documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.md` con las 17 secciones del dominio, sin modificar ningún archivo existente del repositorio.

#### Scenario: Documento creado sin tocar archivos existentes
- **WHEN** el cambio se implementa
- **THEN** SHALL existir el archivo Markdown con todas las secciones y no SHALL haberse modificado ningún archivo preexistente

### Requirement: Entregable DOCX equivalente
El sistema SHALL entregar además una versión `documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.docx` con contenido equivalente al Markdown (mismas 17 secciones, con títulos, tablas y viñetas), generada mediante un script auxiliar en `scratch/`.

#### Scenario: DOCX generado
- **WHEN** la implementación del cambio finaliza
- **THEN** SHALL existir el archivo `.docx` con las mismas secciones que el Markdown canónico

### Requirement: Consistencia con el modelo ER existente
El documento SHALL ser consistente con el modelo entidad-relación existente (`documentacion/angel_vision.drawio.html`): no SHALL inventar entidades, relaciones ni atributos que contradigan el ER actual.

#### Scenario: Consistencia verificada
- **WHEN** se valida el entregable contra el modelo ER de 26 tablas
- **THEN** SHALL no existir entidades nuevas ni contradicciones con el ER existente
