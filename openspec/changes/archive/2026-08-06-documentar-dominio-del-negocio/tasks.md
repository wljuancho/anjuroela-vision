## 1. Preparación y lectura de fuentes

- [x] 1.1 Leer y extraer el vocabulario y las reglas de `documentacion/Angel_Vision_Dominio_del_Negocio_v1.0.docx` (objetivo, actores, principios, flujo general, conceptos del dominio, IA en tiempo real, funciones, estados, reglas)
- [x] 1.2 Leer y extraer el contenido de `documentacion/AV-DOC-004_Modelo_del_Dominio_Angel_Vision_v1.0.docx` (lenguaje ubicuo, entidades, reglas, estados, dominio de la IA)
- [x] 1.3 Leer y extraer las capacidades de `documentacion/Angel_Vision_Arquitectura_Funcional_IA_v1.0.docx` (componentes, flujo, memoria espacial, supuestos controlados, retroalimentación visual, mensajes)
- [x] 1.4 Extraer del modelo `documentacion/angel_vision.drawio.html` las 26 tablas y sus columnas/FK para usarlas como fuente de verdad del ER

## 2. Redacción del documento Markdown canónico

- [x] 2.1 Crear `documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.md` con encabezado, versión y estado
- [x] 2.2 Redactar las secciones 1-3: Objetivo del negocio, Actores del negocio y Responsabilidades por actor
- [x] 2.3 Redactar la sección 4: Contextos delimitados (bounded contexts) mapeados a las tablas del ER existente
- [x] 2.4 Redactar la sección 5: Agregados (Devolución, Validación, ResultadoIA, Usuario) con sus raíces e hijos
- [x] 2.5 Redactar la sección 6: Entidades, describiendo las 26 tablas del ER existente
- [x] 2.6 Redactar la sección 7: Objetos valor (placa, consecutivo, cantidades pacas/unidades, estados, referencias de evidencia)
- [x] 2.7 Redactar la sección 8: Eventos de dominio del ciclo de vida (devolución creada, validación iniciada, sesión finalizada, video guardado, consolidado generado, corrección registrada, sincronizada)
- [x] 2.8 Redactar la sección 9: Reglas de negocio (vehículo/placa, origen ERP vía Excel, un supervisor a la vez, última decisión humana, IA nunca decide, offline-first, video como evidencia, solo un video oficial, Excel temporal)
- [x] 2.9 Redactar la sección 10: Casos especiales (productos no esperados, referencias desconocidas, agregables al consolidado, estimaciones con confianza, sin conexión)
- [x] 2.10 Redactar la sección 11: Flujo completo del negocio (ERP → Excel → importación → validación → grabación+IA → video → consolidado → revisión → finalización)
- [x] 2.11 Redactar la sección 12: Máquina de estados (Pendiente → En validación → Procesando → Finalizada → Sincronizada) con transiciones y disparadores
- [x] 2.12 Redactar las secciones 13-15: Responsabilidades de la IA (solo sugeridora), del Supervisor (decisión final) y del Sistema (evidencia, auditoría, trazabilidad, sincronización)
- [x] 2.13 Redactar la sección 16: Diagramas Mermaid del dominio (erDiagram del ER de 26 tablas, stateDiagram de estados, flowchart del flujo del negocio)
- [x] 2.14 Redactar la sección 17: Recomendaciones futuras (reconocimiento de nuevas referencias, entrenamiento supervisado, detección de daños, optimización del recorrido, integración formal con el ERP)
- [x] 2.15 Verificar que el `.md` contiene las 17 secciones completas y sin placeholders

## 3. Generación del documento DOCX

- [x] 3.1 Instalar `python-docx` en el entorno de desarrollo (sin modificar `requirements.txt`)
- [x] 3.2 Crear `scratch/generar_dominio_docx.py` que genere el `.docx` con las mismas 17 secciones (títulos, tablas, viñetas) a partir del contenido del Markdown
- [x] 3.3 Ejecutar el script y confirmar la creación de `documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.docx`
- [x] 3.4 Verificar la paridad de secciones entre el `.md` y el `.docx` (17 secciones equivalentes en ambos)

## 4. Verificación y validación

- [x] 4.1 Confirmar consistencia del documento con el modelo ER de 26 tablas (sin entidades nuevas ni contradicciones)
- [x] 4.2 Confirmar que no se modificó ningún archivo existente (solo se agregaron los 2 documentos y el script)
- [x] 4.3 Ejecutar `openspec validate --changes documentar-dominio-del-negocio` y confirmar que pasa
