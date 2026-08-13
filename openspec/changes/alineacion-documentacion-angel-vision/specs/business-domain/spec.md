## MODIFIED Requirements

### Requirement: Reglas de negocio
El documento SHALL enumerar las reglas de negocio del dominio (una devolución pertenece a un vehículo, proviene exclusivamente del ERP vía Excel, solo un supervisor valida a la vez, el supervisor tiene la última decisión, la IA nunca decide, el sistema funciona offline y sincroniza, el video se conserva como evidencia, solo existe un video oficial por sesión pese a permitir múltiples intentos temporales de grabación, el Excel es temporal).

#### Scenario: Reglas preservadas
- **WHEN** un lector revisa la sección "Reglas de negocio"
- **THEN** SHALL encontrar las reglas provenientes de la documentación existente sin contradicciones entre sí

#### Scenario: Un video oficial por sesión
- **WHEN** un lector revisa la regla del video en la sección "Reglas de negocio"
- **THEN** SHALL encontrar que durante la sesión pueden existir múltiples intentos temporales de grabación y que al finalizar la sesión solo existe un video oficial asociado

### Requirement: Casos especiales
El documento SHALL describir los casos especiales del negocio, incluyendo productos no esperados, referencias desconocidas, productos agregables al consolidado con confirmación del supervisor, inferencia controlada con nivel de confianza, pacas abiertas o plásticos modificados y funcionamiento sin conexión con sincronización posterior.

#### Scenario: Productos no esperados
- **WHEN** un lector revisa los casos especiales
- **THEN** SHALL encontrar cómo se maneja un producto encontrado que no está en la devolución (se detecta, se intenta identificar su referencia, puede agregarse al consolidado y requiere confirmación del supervisor)

#### Scenario: Referencias desconocidas
- **WHEN** un lector revisa los casos especiales
- **THEN** SHALL encontrar que una referencia no registrada en el catálogo se marca como desconocida y que el supervisor puede registrarla posteriormente o decidir su inclusión en el consolidado

#### Scenario: Inferencia controlada
- **WHEN** un lector revisa los casos especiales
- **THEN** SHALL encontrar que la IA puede estimar cantidades con suficiente evidencia visual, marcando la estimación con nivel de confianza y sujeto a confirmación del supervisor

### Requirement: Flujo completo del negocio
El documento SHALL describir el flujo completo del negocio de extremo a extremo: el ERP exporta el Excel, Angel Vision importa la devolución, el supervisor selecciona y valida, la cámara graba mientras la IA analiza en tiempo real, el supervisor puede detener y repetir la grabación, se conserva el video oficial al finalizar, se genera el resultado temporal de IA, el supervisor revisa y ajusta el consolidado, y se finaliza la validación.

#### Scenario: Flujo detallado
- **WHEN** un lector revisa la sección "Flujo completo del negocio"
- **THEN** SHALL encontrar el flujo paso a paso desde la importación del Excel hasta la validación finalizada

#### Scenario: Cámara e IA simultáneas
- **WHEN** un lector revisa el flujo durante la validación
- **THEN** SHALL encontrar que la cámara graba y la IA analiza en tiempo real de forma simultánea, sin que el supervisor deba subir un video terminado para su análisis posterior

### Requirement: Responsabilidades de la IA
El documento SHALL definir las responsabilidades de la IA: detectar referencias, clasificar, rastrear, contar provisionalmente, diferenciar presentaciones, diferenciar pacas y unidades, detectar pacas abiertas o plásticos modificados, detectar productos no esperados y desconocidos, mantener memoria espacial temporal para evitar doble conteo, comparar contra la devolución, generar niveles de confianza, realizar inferencia controlada y guiar al supervisor con sugerencias. La IA SHALL ser solo sugeridora y SHALL trabajar en tiempo real mientras la cámara está activa.

#### Scenario: La IA solo sugiere
- **WHEN** un lector revisa las responsabilidades de la IA
- **THEN** SHALL encontrar que la IA genera evidencia y recomendaciones pero nunca modifica los datos finales de la devolución ni decide el consolidado

#### Scenario: La IA no decide
- **WHEN** un lector revisa las responsabilidades de la IA
- **THEN** SHALL encontrar explícitamente que la IA no aprueba cantidades, no finaliza validaciones, no sustituye al supervisor y toda cantidad aprobada es decisión humana

#### Scenario: IA en tiempo real
- **WHEN** un lector revisa la relación cámara-IA
- **THEN** SHALL encontrar que la IA procesa el flujo de cámara en tiempo real durante la grabación y que sus resultados son temporales hasta la revisión del supervisor

### Requirement: Responsabilidades del Supervisor
El documento SHALL definir las responsabilidades del supervisor: seleccionar la devolución, iniciar y finalizar la validación, iniciar y detener la grabación, decidir repetir la grabación, recorrer el vehículo guiado por la IA, revisar el consolidado, ajustar cantidades y tomar la decisión final.

#### Scenario: Decisión final humana
- **WHEN** un lector revisa las responsabilidades del supervisor
- **THEN** SHALL encontrar que toda decisión final sobre el consolidado corresponde al supervisor

#### Scenario: Reintentos de grabación
- **WHEN** un lector revisa las responsabilidades del supervisor sobre la grabación
- **THEN** SHALL encontrar que el supervisor puede detener y volver a grabar durante la sesión, y que solo el intento seleccionado al finalizar se conserva como video oficial

### Requirement: Responsabilidades del Sistema
El documento SHALL definir las responsabilidades del sistema: importar el Excel del ERP, crear la devolución, conservar el video oficial como evidencia de la validación, mantener los intentos temporales de grabación solo mientras la sesión está activa, registrar auditoría de toda modificación, generar el consolidado, mantener la trazabilidad y soportar operación offline con sincronización.

#### Scenario: Evidencia y auditoría
- **WHEN** un lector revisa las responsabilidades del sistema
- **THEN** SHALL encontrar que toda validación queda registrada y respaldada por el video oficial como evidencia y que toda modificación queda auditada

#### Scenario: Intentos temporales
- **WHEN** un lector revisa el manejo de los intentos de grabación
- **THEN** SHALL encontrar que los intentos temporales pueden existir solo como archivos temporales/locales durante la sesión y que al finalizar únicamente el video oficial se conserva en el sistema

## ADDED Requirements

### Requirement: Video oficial e intentos de grabación
El documento SHALL definir explícitamente la regla del video: durante una sesión de validación el supervisor puede iniciar, detener y volver a grabar en uno o varios intentos; los intentos no seleccionados no se consideran video oficial; solo cuando el supervisor finaliza la validación se conserva el video seleccionado como video oficial; una sesión finalizada SHALL tener como máximo un video oficial.

#### Scenario: Reintento descarta intento anterior
- **WHEN** el supervisor vuelve a grabar durante la sesión
- **THEN** SHALL encontrarse que el intento anterior no se considera video oficial y puede reemplazarse o eliminarse como archivo temporal

#### Scenario: Un solo video oficial en BD
- **WHEN** una sesión de validación finaliza
- **THEN** SHALL conservarse un único video oficial asociado a la sesión y SHALL no convertirse los intentos temporales en múltiples videos oficiales en la base de datos

### Requirement: Memoria espacial temporal
El documento SHALL definir que la memoria espacial de la IA existe únicamente durante la validación actual: permite recordar zonas inspeccionadas, objetos rastreados y posiciones espaciales para evitar contar dos veces el mismo producto, y SHALL no convertirse automáticamente en memoria permanente del sistema; el conocimiento permanente de productos proviene del catálogo de referencias y del sistema de entrenamiento.

#### Scenario: Alcance temporal de la memoria espacial
- **WHEN** un lector revisa la memoria espacial
- **THEN** SHALL encontrar que su alcance se limita a la validación en curso y que no se persiste como conocimiento permanente salvo lo que el catálogo o el entrenamiento definen

### Requirement: Inferencia controlada
El documento SHALL definir que la IA puede inferir cantidades cuando exista suficiente evidencia visual y contexto espacial, marcando el resultado como estimación con nivel de confianza y explicación; la estimación SHALL ser una sugerencia, SHALL nunca convertirse automáticamente en cantidad aprobada, y si la confianza es insuficiente la IA SHALL solicitar una mejor vista.

#### Scenario: Estimación con confianza
- **WHEN** la IA infiere una cantidad en una zona parcialmente oculta con evidencia visual suficiente
- **THEN** SHALL marcarse como estimación con nivel de confianza y sujeto a decisión del supervisor

#### Scenario: Confianza insuficiente
- **WHEN** la IA no cuenta con evidencia visual suficiente
- **THEN** SHALL solicitar una mejor vista o repetir el recorrido y SHALL no presentar la cantidad como aprobada

### Requirement: Pacas y unidades
El documento SHALL definir las reglas de diferenciación de la IA: distinguir paca cerrada, unidad individual, paca abierta y plástico o envoltura modificada; si un plástico contiene la cantidad habitual de la presentación y todos los productos son iguales puede sugerirse que es una paca; si el plástico está modificado o contiene menos unidades de las esperadas o unidades de diferentes referencias, la IA SHALL analizar los productos individualmente sin asumir una paca.

#### Scenario: Plástico con contenido habitual
- **WHEN** la IA observa un plástico que parece contener una paca normal con productos iguales y la cantidad habitual de la presentación
- **THEN** SHALL poder sugerir que corresponde a una paca, como resultado de IA sujeto a revisión humana

#### Scenario: Plástico modificado o mixto
- **WHEN** el plástico está modificado, contiene menos unidades de las esperadas o unidades de diferentes referencias
- **THEN** SHALL analizar las unidades individualmente, identificar las referencias presentes y SHALL no contarlas como una sola paca

### Requirement: Productos no esperados y desconocidos
El documento SHALL definir el tratamiento de productos no esperados: la IA los detecta, intenta identificar su referencia; si la referencia es conocida se marca como producto no esperado en la comparación; si no está registrada se marca como referencia desconocida; el supervisor puede registrarla posteriormente y decidir agregarla al consolidado; la IA SHALL no agregar automáticamente productos al consolidado final.

#### Scenario: Producto no esperado con referencia conocida
- **WHEN** la IA detecta un producto no incluido en la devolución y su referencia es conocida
- **THEN** SHALL marcarse como producto no esperado en la comparación y quedar disponible para que el supervisor decida su inclusión

#### Scenario: Referencia desconocida
- **WHEN** la IA detecta un producto cuya referencia no está registrada en el catálogo
- **THEN** SHALL marcarse como referencia desconocida y permitir que el supervisor la registre o la descarte, sin inclusión automática al consolidado

### Requirement: Resultado temporal de IA y consolidado final
El documento SHALL separar claramente el resultado temporal de la IA del consolidado final: la IA genera información temporal (detecciones, conteos, comparación y sugerencias); el supervisor revisa y puede modificar pacas, unidades, referencias, productos encontrados y productos no esperados; cuando el supervisor finaliza se conserva el valor final aprobado con su historial de corrección auditado; mientras la validación no esté finalizada el sistema SHALL conservar el valor de IA y, si existe modificación provisional, ambos valores hasta la finalización.

#### Scenario: Valores conservados durante la revisión
- **WHEN** una validación aún no está finalizada y el supervisor realizó modificaciones provisionales
- **THEN** SHALL conservarse el valor de IA y el valor modificado provisional hasta la finalización

#### Scenario: Trazabilidad de la decisión final
- **WHEN** el supervisor finaliza la validación con valores distintos a los de la IA
- **THEN** SHALL conservarse la trazabilidad con historial de corrección y la modificación queda auditada

### Requirement: Offline-first y sincronización
El documento SHALL definir que el sistema continúa funcionando sin Internet: el dispositivo móvil conserva temporalmente la sesión, el estado del proceso, los datos de la devolución necesarios, resultados temporales, detecciones, conteos, memoria espacial necesaria, eventos pendientes y la evidencia en video según las reglas de almacenamiento local; al recuperar la conexión se sincronizan los cambios, se envían resultados, se sincronizan estados, se resuelven conflictos según las reglas y se conserva la trazabilidad sin pérdida de información.

#### Scenario: Operación sin conexión
- **WHEN** el dispositivo móvil queda sin Internet durante la validación
- **THEN** SHALL poder continuar la sesión, conservar los resultados temporales y encolar los eventos pendientes para sincronizar después

#### Scenario: La sincronización no sobrescribe la decisión humana
- **WHEN** se sincronizan datos tras la operación offline
- **THEN** SHALL resolverse que la IA no sobrescribe una decisión final tomada por el supervisor y SHALL conservarse la trazabilidad del conflicto
