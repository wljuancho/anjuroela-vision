## Purpose

Define el documento canónico de arquitectura funcional de IA de Angel Vision: descripción del pipeline en tiempo real de visión artificial (cámara e IA simultáneas), responsabilidades de la IA (solo sugerir, nunca decidir), memoria espacial temporal, inferencia controlada, alcance limitado al contexto de validación y entregable DOCX alineado con el dominio, los casos de uso y la API REST.

## ADDED Requirements

### Requirement: Propósito del documento
El documento SHALL declarar su propósito: definir la arquitectura funcional del microservicio de IA de Angel Vision, el pipeline de visión artificial en tiempo real y la interacción con la cámara, la app móvil, el backend y el supervisor, aclarando que la IA es un asistente de validación y no toma decisiones finales.

#### Scenario: Se declara el propósito
- **WHEN** un lector abre la sección "Propósito y alcance" del documento
- **THEN** SHALL encontrar la descripción del propósito, el alcance (solo validación de devoluciones) y la aclaración de que la IA no decide

### Requirement: La IA no es un chatbot
El documento SHALL aclarar que la IA de Angel Vision no es un chatbot ni un asistente conversacional general: SHALL no analizar conversaciones ni audio externo, SHALL no mantener diálogos fuera del contexto de validación y su conocimiento SHALL limitarse al contexto de la validación en curso, al catálogo de referencias autorizado y al sistema de entrenamiento.

#### Scenario: Alcance limitado
- **WHEN** un lector revisa el alcance de la IA
- **THEN** SHALL encontrar que la IA solo procesa el contexto de la validación (video/imágenes de cámara, catálogo de productos autorizado y estado de la sesión) y no datos conversacionales o audio externo

### Requirement: Pipeline de IA en tiempo real
El documento SHALL describir el pipeline de IA en tiempo real con los pasos: CAMARA → FRAME → PREPROCESAMIENTO → DETECCION → CLASIFICACION → TRACKING → MEMORIA ESPACIAL → IDENTIFICACION PACA/UNIDAD → CONTEO → COMPARACION → CONFIANZA → SUGERENCIA → RESULTADO TEMPORAL → CONSOLIDADO → SUPERVISOR → CONSOLIDADO FINAL, indicando que la cámara y la IA trabajan simultáneamente durante la grabación.

#### Scenario: Flujo simultáneo de cámara e IA
- **WHEN** un lector revisa el pipeline
- **THEN** SHALL encontrar que la IA procesa el flujo de cámara en tiempo real mientras se graba, y que el supervisor no debe subir un video terminado para que la IA lo analice posteriormente

#### Scenario: Resultado temporal hasta el supervisor
- **WHEN** un lector revisa el final del pipeline
- **THEN** SHALL encontrar que la IA produce un resultado temporal que pasa a revisión del supervisor y que el consolidado final es decisión humana

### Requirement: Responsabilidades de la IA
El documento SHALL definir que la IA detecta, clasifica, rastrea, cuenta provisionalmente, mantiene memoria espacial temporal, identifica pacas y unidades, compara contra la devolución, genera niveles de confianza y sugiere; y SHALL definir explícitamente que la IA nunca aprueba cantidades, no modifica la devolución, no finaliza validaciones y no decide el consolidado final.

#### Scenario: La IA solo sugiere
- **WHEN** un lector revisa las responsabilidades de la IA
- **THEN** SHALL encontrar que la IA genera evidencia, confianza y sugerencias y que toda cantidad aprobada es decisión del supervisor

#### Scenario: Prohibición de decisión
- **WHEN** un lector revisa qué no hace la IA
- **THEN** SHALL encontrar explícitamente que la IA no decide, no aprueba y no finaliza validaciones

### Requirement: Memoria espacial temporal
El documento SHALL definir la memoria espacial de la IA como de alcance temporal limitado a la validación en curso: almacena la información espacial de la escena (posiciones, zonas inspeccionadas, objetos rastreados) para evitar conteos duplicados, y SHALL no persistirse como conocimiento permanente; el conocimiento permanente SHALL provenir del catálogo de referencias y del sistema de entrenamiento.

#### Scenario: Memoria limitada a la validación
- **WHEN** un lector revisa la memoria espacial
- **THEN** SHALL encontrar que su alcance es la validación actual y que no se convierte en memoria permanente del sistema

### Requirement: Inferencia controlada
El documento SHALL definir que la IA puede inferir cantidades cuando exista suficiente evidencia visual y contexto espacial, marcando el resultado como estimación con nivel de confianza y explicación; la estimación SHALL ser sugerencia y SHALL nunca convertirse en cantidad aprobada; si la confianza es insuficiente, la IA SHALL solicitar una mejor vista.

#### Scenario: Estimación con confianza
- **WHEN** la IA estima una cantidad con evidencia visual suficiente
- **THEN** SHALL marcarse como estimación con nivel de confianza y sujeto a revisión del supervisor

#### Scenario: Confianza insuficiente
- **WHEN** la IA no dispone de evidencia visual suficiente
- **THEN** SHALL solicitar una mejor vista o repetir el recorrido y SHALL no presentar la cantidad como aprobada

### Requirement: Pacas y unidades
El documento SHALL definir que la IA distingue paca cerrada, unidad individual, paca abierta y plástico o envoltura modificada: si el plástico contiene la cantidad habitual de la presentación y productos iguales, puede sugerir que es una paca; si el plástico está modificado o contiene menos unidades de las esperadas o unidades de diferentes referencias, la IA SHALL analizar los productos individualmente sin asumir una paca.

#### Scenario: Paca normal
- **WHEN** la IA observa un plástico con productos iguales y la cantidad habitual de la presentación
- **THEN** SHALL poder sugerir que corresponde a una paca, como resultado de IA sujeto a revisión humana

#### Scenario: Plástico modificado o mixto
- **WHEN** el plástico está modificado o contiene menos unidades de las esperadas o diferentes referencias
- **THEN** SHALL analizar las unidades individualmente, identificar las referencias presentes y SHALL no contarlas como una sola paca

### Requirement: Productos no esperados y desconocidos
El documento SHALL definir que la IA detecta productos no esperados e intenta identificar su referencia: si la referencia es conocida se marca como producto no esperado en la comparación; si no está registrada se marca como referencia desconocida; el supervisor puede registrarla y decidir agregarla al consolidado; la IA SHALL no agregar automáticamente productos al consolidado final.

#### Scenario: Producto no esperado con referencia conocida
- **WHEN** la IA detecta un producto no incluido en la devolución y su referencia es conocida
- **THEN** SHALL marcarse como producto no esperado y quedar disponible para que el supervisor decida su inclusión

#### Scenario: Referencia desconocida
- **WHEN** la IA detecta un producto cuya referencia no está registrada
- **THEN** SHALL marcarse como referencia desconocida y el supervisor decide registrarla o descartarla, sin inclusión automática

### Requirement: Resultado temporal y consolidado final
El documento SHALL separar el resultado temporal de IA (detecciones, conteos, comparación, sugerencias y confianza) del consolidado final (cantidades aprobadas por el supervisor): la IA publica su resultado temporal; el supervisor revisa, corrige y aprueba; el sistema registra el historial de corrección y conserva la trazabilidad.

#### Scenario: Separación de valores
- **WHEN** un lector revisa los resultados de la IA
- **THEN** SHALL encontrar el resultado temporal de IA diferenciado del consolidado final aprobado

#### Scenario: Trazabilidad de correcciones
- **WHEN** el supervisor modifica cantidades respecto al resultado de la IA
- **THEN** SHALL documentarse el registro del historial de corrección y la auditoría

### Requirement: Integración y desacople
El documento SHALL describir la integración del microservicio de IA (`services/vision-ai`, FastAPI) desacoplado del backend: se comunica con la app móvil y el backend mediante eventos y streaming (WebSocket) para recibir el flujo de cámara y entregar detecciones, confianza y sugerencias, sin acoplar sus modelos ni su entrenamiento a los servicios de negocio.

#### Scenario: Microservicio desacoplado
- **WHEN** un lector revisa la arquitectura de integración
- **THEN** SHALL encontrar que la IA es un microservicio independiente que se comunica por eventos/streaming y que no comparte acoplamiento interno con el backend NestJS

#### Scenario: Comunicación por eventos
- **WHEN** un lector revisa los canales de comunicación
- **THEN** SHALL encontrar el streaming de cámara hacia la IA y los eventos de detección, confianza y sugerencia hacia la app y el backend

### Requirement: Entregable DOCX corregido en su lugar
El sistema SHALL corregir el documento existente `documentacion/Angel_Vision_Arquitectura_Funcional_IA_v1.0.docx` en su ubicación actual (sin crear copias ni renombrar archivos), actualizando su versión interna a v1.1 con fecha e historial, de modo que su contenido cumpla todos los requisitos anteriores y sea coherente con el dominio, los casos de uso y la API REST.

#### Scenario: Documento corregido sin copias
- **WHEN** la implementación del cambio finaliza
- **THEN** SHALL existir el archivo `documentacion/Angel_Vision_Arquitectura_Funcional_IA_v1.0.docx` actualizado con versión interna v1.1 y SHALL no existir archivos duplicados ni renombrados de este documento

#### Scenario: Coherencia con el resto de la documentación
- **WHEN** se valida el contenido del documento corregido
- **THEN** SHALL no presentar contradicciones con el dominio, los casos de uso, el modelo Prisma ni la API REST corregidos
