## 1. Estructura del documento

- [x] 1.1 Crear `documentacion/Casos_de_Uso_Angel_Vision_v1.0.md` con portada (título, versión v1.0, estado, fuentes, fecha) y tabla de contenido
- [x] 1.2 Escribir la sección "Propósito y alcance" declarando el objetivo del documento y que la decisión final es humana
- [x] 1.3 Escribir la sección "Actores del sistema" (Operador ERP, Supervisor, Administrador, Sistema, Microservicio IA) consistente con el dominio
- [x] 1.4 Escribir la nota de equivalencia terminológica Factura ⇄ Devolución del ERP
- [x] 1.5 Definir la plantilla estándar de 16 atributos por caso de uso y documentar los campos técnicos (tablas, servicios, módulos, API, pantallas) con nomenclatura existente

## 2. Acceso, Seguridad e Importación

- [x] 2.1 Documentar UC-01 Login (autenticación, sesión, seguridad) con los 16 atributos
- [x] 2.2 Documentar UC-02 Carga de Excel (carga del archivo de devoluciones del ERP) con los 16 atributos
- [x] 2.3 Documentar UC-03 Importación de Factura (mapeo del Excel a devolución y detalle_devolucion) con los 16 atributos

## 3. Preparación de Validaciones

- [x] 3.1 Documentar UC-04 Listado de Validaciones (consulta y filtros de devoluciones pendientes) con los 16 atributos
- [x] 3.2 Documentar UC-05 Asignación de Supervisor (asignación exclusiva de una devolución a un supervisor) con los 16 atributos

## 4. Validación en Campo (parte I: inicio y captura)

- [x] 4.1 Documentar UC-06 Inicio de Validación (estado Pendiente → En validación, creación de sesión) con los 16 atributos
- [x] 4.2 Documentar UC-07 Captura de Video (grabación de la cámara como evidencia) con los 16 atributos
- [x] 4.3 Documentar UC-08 Procesamiento IA (análisis en tiempo real del flujo de video) con los 16 atributos

## 5. Validación en Campo (parte II: análisis y comparación)

- [x] 5.1 Documentar UC-09 Detección de Productos (detección de referencias, presentaciones, pacas/unidades) con los 16 atributos
- [x] 5.2 Documentar UC-10 Comparación Factura (comparación de lo detectado contra el detalle_devolucion) con los 16 atributos
- [x] 5.3 Documentar UC-11 Productos No Registrados (productos no esperados/desconocidos y su agregación al consolidado) con los 16 atributos

## 6. Validación en Campo (parte III: corrección y cierre)

- [x] 6.1 Documentar UC-12 Corrección Manual (ajuste de cantidades y referencias por el supervisor, con historial de corrección) con los 16 atributos
- [x] 6.2 Documentar UC-13 Guardar Consolidado (generación y guardado del consolidado con detalle_consolidado) con los 16 atributos
- [x] 6.3 Documentar UC-14 Finalizar Validación (cierre de la validación, estado Finalizada) con los 16 atributos
- [x] 6.4 Documentar UC-15 Sincronización de Datos (operación offline y sincronización posterior) con los 16 atributos

## 7. Información y Gestión

- [x] 7.1 Documentar UC-16 Reportes (reportes de validaciones, correcciones y conciliaciones) con los 16 atributos
- [x] 7.2 Documentar UC-17 Dashboard (estadísticas en tiempo real para el Administrador) con los 16 atributos
- [x] 7.3 Documentar UC-18 Administración (gestión de usuarios, roles, permisos, catálogos y vehículos) con los 16 atributos
- [x] 7.4 Documentar UC-19 Configuración (parámetros del sistema, modelos IA y umbrales) con los 16 atributos
- [x] 7.5 Documentar UC-20 Entrenamiento IA (entrenamiento supervisado de modelos con imagen_entrenamiento) con los 16 atributos
- [x] 7.6 Documentar UC-21 Auditoría y Trazabilidad (registro de eventos de dominio en la tabla evento) con los 16 atributos

## 8. Diagramas

- [x] 8.1 Añadir el diagrama Mermaid `flowchart` general del sistema
- [x] 8.2 Añadir un diagrama Mermaid de flujo por agrupación de casos de uso (Importación, Validación en campo, Información y Gestión)
- [x] 8.3 Añadir la máquina de estados Mermaid (Pendiente → En validación → Procesando → Finalizada → Sincronizada) en los casos de uso que la requieran

## 9. Generación del DOCX

- [x] 9.1 Crear `scratch/generar_casos_uso_docx.py` siguiendo el patrón de `scratch/generar_dominio_docx.py` con las mismas secciones del Markdown
- [x] 9.2 Ejecutar el script y verificar que genera `documentacion/Casos_de_Uso_Angel_Vision_v1.0.docx`
- [x] 9.3 Verificar paridad de secciones, títulos, tablas y viñetas entre el Markdown canónico y el DOCX

## 10. Verificación y consistencia

- [x] 10.1 Validar que las "Tablas involucradas" de todos los casos de uso pertenecen al modelo ER de 26 tablas
- [x] 10.2 Validar que los eventos generados reutilizan los eventos de dominio existentes y la regla "la IA solo sugiere, el supervisor decide" en todos los casos de uso aplicables
- [x] 10.3 Verificar que ningún archivo preexistente fue modificado (solo se añaden el Markdown, el DOCX y el script de `scratch/`)
- [x] 10.4 Ejecutar `openspec validate --change angel-vision-use-cases` y confirmar que el cambio valida sin errores
