# vision-benchmark

## Purpose

Define el contrato del harness de benchmark tecnológico de visión IA de Angel Vision (ETAPA 0): ejecución aislada de candidatos de detección, embedding y búsqueda vectorial con un protocolo de métricas uniforme, registro de licencias y producción de una tabla comparativa objetiva y reproducible, sin modificar ningún componente productivo ni seleccionar todavía la tecnología definitiva de producción.

## ADDED Requirements

### Requirement: Aislamiento del benchmark respecto al código productivo
El benchmark SHALL ejecutarse de forma aislada sin modificar ningún componente productivo de `services/vision-ai` (incluyendo `IDetectionEngine`, `HeadlessDetectionEngine`, el pipeline `analyze`, `CompositionRoot`), ni el `requirements.txt` de producción, ni código Android.

#### Scenario: Ejecución del benchmark no altera producción
- **WHEN** se ejecuta cualquier script del benchmark
- **THEN** ningún módulo productivo existente resulta modificado y todas las dependencias nuevas permanecen confinadas al entorno y manifiesto del propio benchmark

### Requirement: Protocolo de métricas para detectores
El benchmark SHALL medir cada candidato de detección con métricas uniformes: modelo, tamaño en disco, formato, RAM utilizada, tiempo de carga, tiempo de inferencia, FPS aproximados, uso de CPU, aceleración disponible, latencia p50 y latencia p95.

#### Scenario: Medición comparable entre detectores
- **WHEN** se comparan dos o más candidatos de detección (por ejemplo YOLOX-nano vs RTMDet-Tiny vs PP-PicoDet)
- **THEN** ambos cuentan con valores registrados para el mismo conjunto de métricas bajo idéntico protocolo (calentamiento, número de repeticiones, resolución de entrada y condiciones de máquina)

#### Scenario: Referencia AGPL claramente marcada
- **WHEN** se incluye un candidato Ultralytics (YOLOv8n/YOLO11n) como referencia técnica
- **THEN** sus resultados quedan etiquetados explícitamente como solo-comparación y la tabla registra su licencia AGPL con la prohibición de uso como dependencia de producción

### Requirement: Protocolo de métricas para embedders
El benchmark SHALL medir cada candidato de embedding visual con métricas uniformes: modelo, tamaño, dimensiones del embedding, tiempo de inferencia, RAM, latencia p50 y latencia p95, operando sobre crops de imágenes del conjunto mínimo controlado.

#### Scenario: Comparación DINOv2 vs CLIP
- **WHEN** se comparan los embedders candidatos (mínimo DINOv2 ViT-S/14 y CLIP ViT-B/32)
- **THEN** el informe presenta ambas mediciones con las mismas métricas y condiciones de ejecución

### Requirement: Simulación de búsqueda vectorial contra catálogo
El benchmark SHALL simular una búsqueda vectorial en proceso contra un catálogo mínimo de al menos 5.000 referencias, midiendo tiempo de búsqueda, RAM, comportamiento de top-k y similitud por producto punto y coseno, tanto consultando con 1 embedding como con 5 embeddings por consulta, en CPU.

#### Scenario: Consulta con catálogo de 5.000 referencias
- **WHEN** se ejecuta el escenario de búsqueda con 5.000 referencias y 1 embedding por consulta
- **THEN** se registran tiempo de búsqueda, RAM utilizada, resultados top-k y similitud calculada por producto punto y coseno

#### Scenario: Consulta multi-embedding
- **WHEN** se ejecuta el escenario de consulta con 5 embeddings por consulta
- **THEN** se registran las mismas métricas que en la consulta simple, permitiendo comparar el costo adicional

#### Scenario: Escenario opcional ampliado
- **WHEN** se habilita el escenario opcional de 25.000 vectores
- **THEN** se registran las mismas métricas y el informe indica que es un escenario opcional fuera del mínimo exigido

### Requirement: Evaluación de runtimes de ejecución
El benchmark SHALL evaluar ONNX Runtime como runtime obligatorio, intentar OpenVINO Execution Provider cuando sea viable en el hardware disponible, y mantener CPU como fallback garantizado, registrando qué aceleración estuvo disponible en cada medición.

#### Scenario: OpenVINO no viable
- **WHEN** OpenVINO Execution Provider no puede inicializarse en el hardware de desarrollo
- **THEN** las mediciones continúan con fallback CPU y el informe documenta la no viabilidad en lugar de descartar al candidato

### Requirement: Registro de licencias por candidato
El informe del benchmark SHALL registrar para cada candidato su licencia, implicaciones para un producto comercial, permiso de distribución y permiso de uso en producción.

#### Scenario: Ficha de licencia completa
- **WHEN** se genera el informe comparativo final
- **THEN** cada candidato aparece con licencia declarada y evaluación de implicaciones comerciales, distribución y uso en producción

### Requirement: Datos mínimos controlados
El benchmark SHALL utilizar únicamente imágenes públicas pequeñas, sintéticas, de prueba o un conjunto mínimo controlado registrado con su procedencia, sin descargar datasets comerciales grandes ni crear datasets de producción.

#### Scenario: Procedencia de datos documentada
- **WHEN** se ejecutan las mediciones
- **THEN** el informe lista el conjunto de datos utilizado con origen y justificación de su tamaño mínimo

### Requirement: Tabla comparativa objetiva
El benchmark SHALL producir una tabla única comparable que incluya por candidato: modelo, tamaño, RAM, latencia p50, latencia p95, FPS, CPU, aceleración, licencia, compatibilidad futura Android y observaciones, permitiendo contrastar objetivamente Detector A vs Detector B vs Detector C y DINOv2 vs CLIP.

#### Scenario: Generación de la tabla final
- **WHEN** concluyen todas las mediciones planificadas
- **THEN** el informe contiene la tabla comparativa completa con todas las columnas exigidas y observaciones por candidato

#### Scenario: Reproducibilidad de resultados
- **WHEN** otro desarrollador repite la ejecución con los mismos scripts y parámetros registrados
- **THEN** puede regenerar las mediciones y la tabla bajo las mismas condiciones documentadas

### Requirement: Alcance informativo del resultado
El resultado del benchmark SHALL declarar explícitamente que BENCHMARK ≠ PRODUCCIÓN y SHALL NOT declarar una decisión definitiva de tecnología de producción; su salida es evidencia para decisiones posteriores.

#### Scenario: Informe sin decisión final
- **WHEN** se publica el informe del benchmark
- **THEN** incluye la advertencia de que los resultados no representan precisión ni desempeño de producción y no proclama ganador definitivo entre YOLOX/RTMDet/PicoDet ni entre DINOv2/CLIP

### Requirement: Notas de portabilidad futura a Android
El benchmark SHALL incluir, como investigación documental, las notas de portabilidad futura de los candidatos hacia Android vía conversión ONNX → LiteRT/TFLite, cubriendo tamaño, cuantización INT8, compatibilidad y posibles restricciones, sin implementar ni instalar herramientas Android.

#### Scenario: Notas documentales sin implementación
- **WHEN** se genera el informe final
- **THEN** contiene la sección de portabilidad Android en formato documental y ninguna herramienta Android fue instalada durante el benchmark salvo lo estrictamente necesario para él
