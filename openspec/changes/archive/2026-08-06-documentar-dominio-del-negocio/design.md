## Contexto

El dominio del negocio de Angel Vision está documentado en tres archivos Word (`documentacion/Angel_Vision_Dominio_del_Negocio_v1.0.docx`, `AV-DOC-004_Modelo_del_Dominio_Angel_Vision_v1.0.docx`, `Angel_Vision_Arquitectura_Funcional_IA_v1.0.docx`) y en el modelo entidad-relación `documentacion/angel_vision.drawio.html`, que define 26 tablas (usuario, rol, permisos, rol_permiso, categoria, producto, Referencia, presentacion, unidad_medida, vehiculo, devolucion, detalle_devolucion, validacion, sesion_validacion, video, resultado_ia, producto_detectado, consolidado, detalle_consolidado, producto_no_registrado, zona_conteo, historial_correcion, evento, modelo_ia, entrenamiento, imagen_entrenamiento). La motivación del cambio está en `proposal.md`.

## Metas / No Metas

**Metas:**
- Consolidar el dominio en un único Markdown canónico en español, versionable y diff-friendly, con las 17 secciones del negocio.
- Mantener fidelidad total con el modelo ER existente (26 tablas) y con el lenguaje ubicuo de AV-DOC-004.
- Generar una versión `.docx` equivalente (mismas 17 secciones) para consumo no técnico.

**No Metas:**
- No escribir código de negocio, ni endpoints, ni esquemas Prisma.
- No modificar ningún archivo existente (los `.docx` originales, el `drawio` y el código permanecen intactos).
- No inventar entidades, relaciones ni atributos nuevos fuera del ER existente.
- No instalar ni alterar dependencias del proyecto (`requirements.txt`, `package.json`).

## Decisiones

**D1 — Markdown como fuente canónica.** El `.md` en `documentacion/` es la fuente de verdad; el `.docx` es un artefacto generado. *Racional:* es diff-friendly, permite Mermaid y revisión por git. *Alternativa:* escribir directamente el `.docx` (menos trazable, duplica mantenimiento).

**D2 — Generación del `.docx` con `python-docx` vía script en `scratch/`.** Se crea `scratch/generar_dominio_docx.py` que construye el `.docx` programáticamente (títulos, tablas, viñetas) con contenido equivalente al Markdown. *Racional:* patrón consistente con los `scaffold_*.py` ya existentes en `scratch/`; no agrega dependencias al `requirements.txt`. *Alternativa:* conversión con pandoc (requiere instalación externa y no garantiza estilos consistentes) o escribir el `.docx` a mano como XML (frágil). `python-docx` se instala solo en el entorno de desarrollo durante la implementación.

**D3 — Mapeo del ER existente a bounded contexts y agregados.** Se derivan exclusivamente de las 26 tablas:
- **Identidad y Acceso**: usuario, rol, permisos, rol_permiso, evento.
- **Catálogos**: categoria, producto, Referencia, presentacion, unidad_medida.
- **Logística de Devoluciones**: vehiculo, devolucion, detalle_devolucion.
- **Validación de Devoluciones**: validacion, sesion_validacion, video, consolidado, detalle_consolidado, historial_correcion, zona_conteo.
- **Inteligencia Artificial**: resultado_ia, producto_detectado, producto_no_registrado, modelo_ia, entrenamiento, imagen_entrenamiento.

Agregados propuestos (raíz → hijos): **Devolución** (detalle_devolucion) · **Validación** (sesion_validacion, video, consolidado, detalle_consolidado, historial_correcion, zona_conteo) · **ResultadoIA** (producto_detectado, producto_no_registrado) · **Usuario** (rol, permisos). *Racional:* el ER existente no declara agregados, por lo que el documento los propone sin alterar el modelo. *Alternativa:* tratar cada tabla como entidad suelta (pierde el invariante de consistencia).

**D4 — Máquina de estados derivada de la documentación:** Pendiente → En validación → Procesando → Finalizada → Sincronizada, con la IA como sugeridora (nunca decisora). Se representa con `stateDiagram` de Mermaid.

**D5 — Diagramas Mermaid en el `.md` y embebidos como bloques de código en el `.docx`.** Word no renderiza Mermaid, por lo que en el `.docx` los diagramas se incluyen como bloques de código etiquetados con su diagrama ER/estados/flujo. *Racional:* no requiere mermaid-cli ni imágenes; mantiene paridad de contenido. *Alternativa:* exportar PNG con mermaid-cli (fuera de alcance).

## Riesgos / Compensaciones

- [Desincronización md↔docx si se edita uno solo] → El script `scratch/generar_dominio_docx.py` se ejecuta desde el contenido del `.md` en la tarea de verificación; se valida que ambas versiones tengan las 17 secciones.
- [Contenido estimado como hecho (supuestos controlados de la IA)] → El documento marca las estimaciones con nivel de confianza y exige confirmación del supervisor (regla heredada de la arquitectura funcional de IA).
- [Interpretación subjetiva de bounded contexts/agregados] → El documento declara explícitamente que los contextos y agregados son una lectura del ER existente y que no alteran el modelo; quedan marcados como propuesta de modelado DDD.
- [El `.docx` puede quedar desactualizado respecto al repo al no ser diff-friendly] → Se regenera con el script en cada cambio del dominio; el `.md` es la única fuente editable.

## Plan de Migración

1. Redactar el `.md` (17 secciones) con base en las fuentes existentes.
2. Crear `scratch/generar_dominio_docx.py` y generar el `.docx`.
3. Verificar paridad de secciones entre `.md` y `.docx`, y consistencia con el ER de 26 tablas.
4. `openspec validate --changes documentar-dominio-del-negocio` como validación final.
5. Rollback: eliminar los dos archivos nuevos y el script; ningún archivo existente se ve afectado.

## Preguntas Abiertas

Ninguna. La numeración del `.docx` queda resuelta como `Dominio_del_Negocio_Angel_Vision_v1.0.docx` para no colisionar con el documento existente `Angel_Vision_Dominio_del_Negocio_v1.0.docx`.
