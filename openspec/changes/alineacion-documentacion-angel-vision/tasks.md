## 1. Preparación

- [x] 1.1 Verificar el estado actual de los 7 documentos en `documentacion/` (MD+DOCX de dominio, casos de uso, Prisma y API REST; DOCX de Arquitectura IA, Dominio del Negocio y AV-DOC-004) y de los scripts generadores de DOCX en `scratch/`
- [ ] 1.2 Confirmar el inventario de contradicciones a corregir en cada documento (regla del video oficial, IA en tiempo real que no decide, memoria espacial temporal, inferencia controlada, pacas vs unidades, productos no esperados/desconocidos, resultado temporal vs consolidado final, offline-first) y fijar la versión interna v1.1 para todos

## 2. Corrección del Dominio del Negocio

- [ ] 2.1 Corregir `documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.md`: regla del video oficial (intentos temporales + un único video oficial), IA en tiempo real que solo sugiere y nunca decide, memoria espacial temporal, inferencia controlada, pacas y unidades, productos no esperados/desconocidos, resultado temporal de IA vs consolidado final, offline-first sin sobrescritura; actualizar versión interna a v1.1 con fecha e historial
- [ ] 2.2 Regenerar `documentacion/Dominio_del_Negocio_Angel_Vision_v1.0.docx` desde el Markdown corregido con el script python-docx existente, preservando las mismas secciones
- [ ] 2.3 Alinear `documentacion/Angel_Vision_Dominio_del_Negocio_v1.0.docx` (edición en su lugar con python-docx, versión interna v1.1) con el dominio canónico sin crear copias
- [ ] 2.4 Alinear `documentacion/AV-DOC-004_Modelo_del_Dominio_Angel_Vision_v1.0.docx` (edición en su lugar con python-docx, versión interna v1.1) con el dominio canónico sin crear copias

## 3. Corrección de Casos de Uso

- [ ] 3.1 Corregir `documentacion/Casos_de_Uso_Angel_Vision_v1.0.md`: caso de uso Captura de Video con reintentos de grabación y video oficial único, ningún caso de uso con la IA decidiendo, resultado temporal de IA vs consolidado final separados, offline-first en Sincronización; versión interna v1.1
- [ ] 3.2 Regenerar `documentacion/Casos_de_Uso_Angel_Vision_v1.0.docx` desde el Markdown corregido con el script python-docx existente

## 4. Corrección del Modelo Prisma

- [ ] 4.1 Corregir `documentacion/Modelo_Prisma_Angel_Vision_v1.0.md`: entidad `video` con un único video oficial por sesión (unicidad), intentos temporales como artefactos locales sin tablas innecesarias, estrategia offline-first y sincronización que no sobrescribe la decisión final del supervisor; versión interna v1.1
- [ ] 4.2 Regenerar `documentacion/Modelo_Prisma_Angel_Vision_v1.0.docx` desde el Markdown corregido con el script python-docx existente

## 5. Corrección de la API REST

- [ ] 5.1 Corregir `documentacion/API_REST_Angel_Vision_v1.0.md`: endpoints de video con intentos/reintentos y video oficial único, subida de video solo para el video oficial, resultado temporal de IA vs consolidado final separados en los endpoints, ningún endpoint permite que la IA decida, sincronización sin sobrescritura; versión interna v1.1
- [ ] 5.2 Regenerar `documentacion/API_REST_Angel_Vision_v1.0.docx` desde el Markdown corregido con el script python-docx existente

## 6. Corrección de la Arquitectura Funcional de IA

- [ ] 6.1 Corregir `documentacion/Angel_Vision_Arquitectura_Funcional_IA_v1.0.docx` en su lugar con python-docx (versión interna v1.1): pipeline de IA en tiempo real cámara+IA simultáneas, la IA no es un chatbot, responsabilidades (solo sugiere, nunca decide), memoria espacial temporal, inferencia controlada, pacas y unidades, productos no esperados/desconocidos, resultado temporal vs consolidado final y desacople de `services/vision-ai` por eventos/streaming

## 7. Verificación y cierre

- [ ] 7.1 Ejecutar el checklist de aceptación: cada regla corregida presente en el documento correspondiente, sin contradicciones cruzadas entre documentos, sin frases de IA que decide, sin copias ni renombramientos de archivos
- [ ] 7.2 Validar el cambio con `openspec validate alineacion-documentacion-angel-vision --strict`
- [ ] 7.3 Entregar el informe final con los 10 puntos: archivos modificados, cambios por archivo, contradicciones encontradas y resueltas, decisiones tomadas, impacto en Prisma/API/IA/Flutter-Web, contradicciones pendientes de decisión humana y confirmación de que no se crearon copias
