import os
import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Pt, RGBColor

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "..", "documentacion", "Dominio_del_Negocio_Angel_Vision_v1.0.docx")

ACCENT = RGBColor(0x1F, 0x4E, 0x79)
CODE_BG = "F2F2F2"
HEAD_BG = "1F4E79"

# ---------------------------------------------------------------------------
# Contenido estructurado (espejo del Markdown canónico, mismas 17 secciones).
# Tipos de nodo:
#   ("h1"|"h2"|"h3", texto)
#   ("p", texto)
#   ("bullets", [items])      viñetas
#   ("numbered", [items])     lista numerada (numeración manual para paridad)
#   ("table", cabecera, filas)
#   ("code", texto)           bloque monoespaciado (Mermaid / diagramas)
# ---------------------------------------------------------------------------

TITLE = "Dominio del Negocio Angel Vision"

METADATA = ("table",
    ["Campo", "Valor"],
    [
        ["Documento", "Dominio del Negocio Angel Vision"],
        ["Versión", "v1.0"],
        ["Estado", "Aprobado"],
        ["Fuentes", "`Angel_Vision_Dominio_del_Negocio_v1.0.docx`, `AV-DOC-004_Modelo_del_Dominio_Angel_Vision_v1.0.docx`, `Angel_Vision_Arquitectura_Funcional_IA_v1.0.docx`, `angel_vision.drawio.html`"],
        ["Última actualización", "2026-08-06"],
    ],
)

SECTIONS = [
    [
        ("h1", "1. Objetivo del negocio"),
        ("p", "Angel Vision es un **sistema de apoyo** para la validación de devoluciones de mercancía mediante **visión artificial**. El sistema:"),
        ("bullets", [
            "Asiste al supervisor durante la validación física de devoluciones usando una cámara y análisis de IA en tiempo real.",
            "**No reemplaza al ERP**: las facturas y devoluciones provienen de un sistema externo y el sistema únicamente importa el Excel exportado.",
            "**No toma decisiones finales**: la IA analiza y sugiere; el supervisor siempre tiene la última decisión.",
            "**No modifica los datos finales por sí mismo**: la IA únicamente genera evidencia y recomendaciones.",
        ]),
        ("p", "El valor del negocio es reducir el error humano, acelerar la validación y garantizar **evidencia en video** de cada devolución, manteniendo el control humano como principio irrenunciable."),
    ],
    [
        ("h1", "2. Actores del negocio"),
        ("table",
            ["Actor", "Rol"],
            [
                ["Operador ERP", "Carga el Excel de devoluciones que llega desde el sistema ERP externo."],
                ["Supervisor", "Realiza la validación física usando la aplicación móvil: inicia/finaliza la grabación, recorre el vehículo y revisa/ajusta el consolidado."],
                ["Administrador", "Consulta estadísticas, videos y auditorías, y administra usuarios y permisos."],
            ],
        ),
    ],
    [
        ("h1", "3. Responsabilidades"),
        ("h2", "3.1 Operador ERP"),
        ("bullets", [
            "Exportar la devolución desde el ERP como archivo Excel.",
            "Cargar el Excel en Angel Vision para la creación de la devolución.",
        ]),
        ("h2", "3.2 Supervisor"),
        ("bullets", [
            "Seleccionar la devolución a validar.",
            "Iniciar y finalizar la validación y la grabación de video.",
            "Recorrer el vehículo guiado por la IA en tiempo real.",
            "Revisar el consolidado generado y ajustar cantidades si es necesario.",
            "Tomar la **decisión final** sobre el resultado de la validación.",
        ]),
        ("h2", "3.3 Administrador"),
        ("bullets", [
            "Consultar estadísticas de validaciones, videos de evidencia y auditorías.",
            "Administrar usuarios, roles y permisos.",
        ]),
    ],
    [
        ("h1", "4. Contextos delimitados (Bounded Context)"),
        ("p", "Los contextos delimitados se derivan del modelo entidad-relación existente (`angel_vision.drawio.html`), agrupando sus tablas en contextos de dominio coherentes. Son una lectura de modelado DDD sobre el ER actual; **no alteran el modelo de datos**."),
        ("h2", "4.1 Identidad y Acceso"),
        ("p", "Gestión de usuarios, roles, permisos y auditoría de acciones del sistema."),
        ("table", ["Entidad", "Propósito"], [
            ["`usuario`", "Cuentas de los actores del sistema."],
            ["`rol`", "Roles funcionales (Operador ERP, Supervisor, Administrador)."],
            ["`permisos`", "Permisos individuales del sistema."],
            ["`rol_permiso`", "Asociación muchos-a-muchos entre roles y permisos."],
            ["`evento`", "Bitácora de auditoría de acciones de usuarios."],
        ]),
        ("h2", "4.2 Catálogos"),
        ("p", "Información maestra de productos, referencias y unidades de empaque."),
        ("table", ["Entidad", "Propósito"], [
            ["`categoria`", "Categorías de productos."],
            ["`producto`", "Productos de la empresa."],
            ["`Referencia`", "Combinación única de código, descripción, presentación y empaque (lenguaje ubicuo: **Referencia**)."],
            ["`presentacion`", "Presentaciones de empaque (p. ej. 400 ml, 1000 ml)."],
            ["`unidad_medida`", "Unidades de medida (pacas, unidades, etc.)."],
        ]),
        ("h2", "4.3 Logística de Devoluciones"),
        ("p", "Registro de los vehículos y las devoluciones importadas desde el ERP."),
        ("table", ["Entidad", "Propósito"], [
            ["`vehiculo`", "Vehículo (identificado por placa) del que proviene la devolución."],
            ["`devolucion`", "Devolución de mercancía proveniente del ERP (lenguaje ubicuo: **Devolución**)."],
            ["`detalle_devolucion`", "Líneas de la devolución: referencia esperada y cantidad de pacas."],
        ]),
        ("h2", "4.4 Validación de Devoluciones"),
        ("p", "Proceso de validación física ejecutado por el supervisor, con sus sesiones, evidencia en video y consolidados."),
        ("table", ["Entidad", "Propósito"], [
            ["`validacion`", "Proceso de validación de una devolución (lenguaje ubicuo: **Validación**)."],
            ["`sesion_validacion`", "Sesión de validación con fechas de inicio y fin (lenguaje ubicuo: **Sesión de Validación**)."],
            ["`video`", "Video oficial de evidencia de la sesión."],
            ["`consolidado`", "Consolidado de la validación (temporal o final)."],
            ["`detalle_consolidado`", "Líneas del consolidado con cantidades esperadas."],
            ["`historial_correcion`", "Correcciones del supervisor sobre cantidades del consolidado."],
            ["`zona_conteo`", "Zonas del recorrido usadas por la memoria espacial de la IA."],
        ]),
        ("h2", "4.5 Inteligencia Artificial"),
        ("p", "Resultados de análisis de IA, entrenamiento de modelos y productos detectados."),
        ("table", ["Entidad", "Propósito"], [
            ["`resultado_ia`", "Resultado global del análisis de IA de una sesión (lenguaje ubicuo: **Resultado IA**)."],
            ["`producto_detectado`", "Referencias detectadas por la IA en la sesión."],
            ["`producto_no_registrado`", "Productos encontrados que no estaban en la devolución."],
            ["`modelo_ia`", "Modelos de visión (versión y fecha de entrenamiento)."],
            ["`entrenamiento`", "Entrenamientos ejecutados sobre un modelo."],
            ["`imagen_entrenamiento`", "Imágenes etiquetadas usadas en el entrenamiento."],
        ]),
    ],
    [
        ("h1", "5. Agregados"),
        ("p", "Los agregados se proponen como lectura DDD del ER existente. Cada agregado tiene una **raíz** que garantiza sus invariantes y entidades hijas."),
        ("table", ["Agregado", "Raíz", "Entidades hijas", "Invariante principal"], [
            ["Devolución", "`devolucion`", "`detalle_devolucion`", "La devolución pertenece a un vehículo y proviene del ERP."],
            ["Validación", "`validacion`", "`sesion_validacion`, `video`, `consolidado`, `detalle_consolidado`, `historial_correcion`, `zona_conteo`", "Solo un supervisor valida una devolución a la vez; un único video oficial."],
            ["ResultadoIA", "`resultado_ia`", "`producto_detectado`, `producto_no_registrado`", "La IA solo sugiere; el supervisor confirma antes de impactar el consolidado."],
            ["Usuario", "`usuario`", "`rol`, `permisos`, `rol_permiso`, `evento`", "Un usuario tiene roles con permisos; toda acción queda auditada."],
        ]),
    ],
    [
        ("h1", "6. Entidades"),
        ("p", "Las 26 entidades del dominio provienen íntegramente del modelo entidad-relación existente."),
        ("table", ["#", "Entidad", "Claves/atributos principales", "Relaciones"], [
            ["1", "`usuario`", "`id_usuario` (PK), apellidos, `password_hash`, `id_rol` (FK)", "N:1 `rol`"],
            ["2", "`rol`", "`id_rol` (PK), nombre, descripcion", "1:N `usuario`, N:M `permisos`"],
            ["3", "`permisos`", "`id_permiso` (PK), nombre, descripcion", "N:M `rol`"],
            ["4", "`rol_permiso`", "`rol_permiso` (PK), `id_rol` (FK), `id_permiso` (FK)", "N:1 `rol`, N:1 `permisos`"],
            ["5", "`categoria`", "`id_categoria` (PK), nombre, descripcion", "1:N `producto`"],
            ["6", "`producto`", "`id_producto` (PK), nombre, descripcion, `id_categoria` (FK)", "1:N `Referencia`, N:1 `categoria`"],
            ["7", "`Referencia`", "`id_referencia` (PK), codigo, descripcion, `id_producto` (FK)", "N:1 `producto`, 1:N `detalle_devolucion`, `producto_detectado`, `detalle_consolidado`"],
            ["8", "`presentacion`", "`id_presentacion` (PK), nombre, descripcion, estado", "Catálogo"],
            ["9", "`unidad_medida`", "`id_unidad` (PK), nombre, abreviatura, estado", "Catálogo"],
            ["10", "`vehiculo`", "`id_vehiculo` (PK), placa, estado", "1:N `devolucion`"],
            ["11", "`devolucion`", "`id_devolucion` (PK), consecutivo, fecha, `id_vehiculo` (FK)", "N:1 `vehiculo`, 1:N `detalle_devolucion`, `validacion`"],
            ["12", "`detalle_devolucion`", "`id_detalle` (PK), `id_devolucion` (FK), `id_referencia` (FK), cantidad_pacas", "N:1 `devolucion`, N:1 `Referencia`"],
            ["13", "`validacion`", "`id_validacion` (PK), `id_devolucion` (FK), `id_supervisor` (FK), estado", "N:1 `devolucion`, N:1 `usuario`, 1:N `sesion_validacion`, `consolidado`"],
            ["14", "`sesion_validacion`", "`id_sesion` (PK), `id_validacion` (FK), fecha_inicio, fecha_fin", "N:1 `validacion`, 1:N `video`, `resultado_ia`, `zona_conteo`"],
            ["15", "`video`", "`id_video` (PK), `id_sesion` (FK), ruta, duracion", "N:1 `sesion_validacion`"],
            ["16", "`resultado_ia`", "`id_resultado` (PK), `id_sesion` (FK), confianza_general", "N:1 `sesion_validacion`, 1:N `producto_detectado`, `producto_no_registrado`"],
            ["17", "`producto_detectado`", "`id_detectado` (PK), `id_resultado` (FK), `id_referencia` (FK), observacion", "N:1 `resultado_ia`, N:1 `Referencia`"],
            ["18", "`consolidado`", "`id_consolidado` (PK), `id_validacion` (FK), fecha, estado", "N:1 `validacion`, 1:N `detalle_consolidado`"],
            ["19", "`detalle_consolidado`", "`id_detalle_consolidado` (PK), `id_consolidado` (FK), `id_referencia` (FK), esperado_pacas", "N:1 `consolidado`, N:1 `Referencia`, 1:N `historial_correcion`"],
            ["20", "`producto_no_registrado`", "`id_producto_no_registrado` (PK), `id_resultado` (FK), nombre_detectado, imagen", "N:1 `resultado_ia`"],
            ["21", "`zona_conteo`", "`id_zona` (PK), `id_sesion` (FK), numero_zona, estado", "N:1 `sesion_validacion`"],
            ["22", "`historial_correcion`", "`id_historial` (PK), `id_detalle_consolidado` (FK), cantidad_original, cantidad_modificada", "N:1 `detalle_consolidado`"],
            ["23", "`evento`", "`id_evento` (PK), `id_usuario` (FK), accion, descripcion", "N:1 `usuario`"],
            ["24", "`modelo_ia`", "`id_modelo` (PK), nombre, version, fecha_entrenamiento", "1:N `entrenamiento`"],
            ["25", "`entrenamiento`", "`id_entrenamiento` (PK), `id_modelo` (FK), fecha, cantidad_imagenes", "N:1 `modelo_ia`, 1:N `imagen_entrenamiento`"],
            ["26", "`imagen_entrenamiento`", "`id_imagene` (PK), `id_entrenamiento` (FK), ruta, etiqueta", "N:1 `entrenamiento`"],
        ]),
    ],
    [
        ("h1", "7. Objetos Valor"),
        ("p", "Objetos valor del dominio: atributos sin identidad propia, definidos por su valor e inmutables."),
        ("table", ["Objeto valor", "Descripción", "Ejemplo"], [
            ["**Placa**", "Identificador del vehículo.", "`ABC-123`"],
            ["**Consecutivo de devolución**", "Número correlativo de la devolución.", "`DEV-2026-000123`"],
            ["**Cantidad de pacas**", "Cantidad de pacas esperadas/detectadas en una línea.", "`12`"],
            ["**Unidades**", "Unidades individuales dentro de una paca abierta.", "`6`"],
            ["**Código de referencia**", "Código único de la referencia.", "`REF-4500`"],
            ["**Estado de validación**", "Estado del ciclo de vida de la validación.", "`Pendiente`, `En validación`, `Procesando`, `Finalizada`, `Sincronizada`"],
            ["**Nivel de confianza**", "Confianza de una estimación de la IA.", "`0.92`"],
            ["**Ruta de evidencia**", "Ubicación del video/imagen de evidencia.", "`s3://angel-vision/returns/...`"],
            ["**Presentación**", "Presentación de empaque (p. ej. 400 ml vs 1000 ml).", "`400 ml`"],
        ]),
    ],
    [
        ("h1", "8. Eventos de dominio"),
        ("p", "Eventos relevantes del ciclo de vida del negocio (candidatos a publicarse en el bus de eventos de la plataforma)."),
        ("table", ["Evento", "Origen", "Descripción"], [
            ["`DevolucionImportada`", "Sistema", "Se importó el Excel y se creó la devolución."],
            ["`DevolucionAsignada`", "Sistema", "Se seleccionó la devolución a validar."],
            ["`ValidacionIniciada`", "Supervisor", "Se inició la validación de la devolución."],
            ["`SesionIniciada`", "Supervisor", "Se inició la grabación / sesión de validación."],
            ["`SesionFinalizada`", "Supervisor", "Terminó la grabación."],
            ["`VideoGuardado`", "Sistema", "Se conservó el video como evidencia."],
            ["`ConsolidadoGenerado`", "IA/Sistema", "La IA generó el consolidado temporal al finalizar el recorrido."],
            ["`CorreccionRegistrada`", "Supervisor", "El supervisor ajustó cantidades del consolidado."],
            ["`ValidacionFinalizada`", "Supervisor", "La validación quedó finalizada con la decisión humana."],
            ["`ValidacionSincronizada`", "Sistema", "El dispositivo offline sincronizó los datos con el servidor."],
        ]),
    ],
    [
        ("h1", "9. Reglas de negocio"),
        ("numbered", [
            "**Una devolución pertenece a un vehículo** identificado por su placa.",
            "La devolución **proviene exclusivamente del ERP** mediante la importación del Excel.",
            "**El Excel es temporal**: una vez importado, el sistema no depende de él.",
            "**Solo un supervisor valida una devolución a la vez.**",
            "**El supervisor tiene la última decisión** sobre el consolidado.",
            "**La IA nunca decide**: solo sugiere y genera evidencia; no modifica los datos finales de la devolución.",
            "El sistema **funciona sin conexión (offline-first)** y sincroniza cuando vuelve el Internet.",
            "**El video se conserva como evidencia** de toda validación.",
            "**Solo existe un video oficial** por sesión de validación.",
            "**Toda validación debe quedar registrada** y **toda modificación auditada**.",
            "Los productos no esperados **pueden agregarse al consolidado**, con confirmación del supervisor.",
        ]),
    ],
    [
        ("h1", "10. Casos especiales"),
        ("bullets", [
            "**Producto no esperado**: la IA detecta un producto que no está en la devolución. El sistema lo marca en naranja, permite agregarlo al consolidado y **requiere confirmación del supervisor**.",
            "**Referencia desconocida**: la IA no logra clasificar la referencia. Genera alerta de \"posible referencia desconocida\" para revisión manual.",
            "**Paca abierta**: la IA detecta una paca abierta y cuenta las unidades visibles, marcando el resultado para confirmación si la confianza es baja.",
            "**Estimaciones controladas**: la IA puede estimar cantidades ocultas en pilas homogéneas (p. ej. una cuadrícula 3×3 con capas consistentes) **solo si** hay evidencia visual suficiente y reglas que la respalden. Toda estimación lleva **nivel de confianza** y **solicita confirmación** cuando la confianza es insuficiente. **Nunca presenta una estimación como un hecho confirmado.**",
            "**Sin conexión**: el supervisor continúa la validación offline; el sistema guarda localmente (Hive/almacenamiento local) y **sincroniza** al recuperar Internet.",
            "**Faltantes**: la IA detecta una posible falta de producto esperado y alerta al supervisor.",
        ]),
    ],
    [
        ("h1", "11. Flujo completo del negocio"),
        ("code", """flowchart LR
    A[ERP exporta Excel] --> B[Angel Vision importa la devolución]
    B --> C[Supervisor selecciona devolución]
    C --> D[Inicia validación]
    D --> E[Cámara graba + IA analiza en tiempo real]
    E --> F[IA guía al supervisor y cuenta productos]
    F --> G[Supervisor recorre el vehículo]
    G --> H[Finalizar grabación]
    H --> I[Sistema guarda el video como evidencia]
    I --> J[IA genera consolidado temporal]
    J --> K[Supervisor revisa y modifica si es necesario]
    K --> L[Validación finalizada]
    L --> M[Oficina: revisión y sincronización]"""),
        ("numbered", [
            "El ERP exporta el Excel con la devolución.",
            "El operador importa el Excel en Angel Vision → se crea la **devolución**.",
            "El **supervisor** selecciona la devolución e inicia la **validación**.",
            "Se inicia la grabación: la cámara graba y la **IA analiza en tiempo real**.",
            "La IA detecta referencias, diferencia presentaciones, pacas y unidades, mantiene memoria espacial y **guía al supervisor** durante el recorrido.",
            "El supervisor recorre el vehículo y finaliza la grabación.",
            "El sistema **guarda el video** como evidencia.",
            "La IA genera el **consolidado** (temporal) comparando lo esperado con lo detectado.",
            "El supervisor **revisa y modifica** el consolidado si es necesario (con correcciones auditadas).",
            "El supervisor **finaliza** la validación (decisión final humana).",
            "Los datos **sincronizan** cuando hay conexión y quedan disponibles para administración y auditoría.",
        ]),
    ],
    [
        ("h1", "12. Máquina de estados"),
        ("code", """stateDiagram-v2
    [*] --> Pendiente: Excel importado (DevolucionImportada)
    Pendiente --> EnValidacion: Supervisor selecciona (ValidacionIniciada)
    EnValidacion --> Procesando: Inicia grabación (SesionIniciada)
    Procesando --> Procesando: IA detecta/guía en tiempo real
    Procesando --> Finalizada: Finaliza grabación y consolidado (ValidacionFinalizada)
    Finalizada --> Sincronizada: Sincronización con servidor
    Sincronizada --> [*]"""),
        ("table", ["Desde", "Hasta", "Disparador"], [
            ["`Pendiente`", "`En validación`", "Supervisor selecciona la devolución y se registra la validación."],
            ["`En validación`", "`Procesando`", "Se inicia la grabación; la IA procesa en tiempo real."],
            ["`Procesando`", "`Finalizada`", "Se finaliza la grabación y el supervisor confirma el consolidado."],
            ["`Finalizada`", "`Sincronizada`", "El dispositivo sincroniza los datos con el servidor."],
        ]),
        ("p", "> Nota: durante `Procesando` la IA solo sugiere; la salida a `Finalizada` siempre requiere la decisión del supervisor."),
    ],
    [
        ("h1", "13. Responsabilidades de la IA"),
        ("p", "La IA **trabaja mientras la cámara está grabando**, analiza en tiempo real y **solo sugiere**:"),
        ("bullets", [
            "**Detectar referencias** de mercancía.",
            "**Diferenciar presentaciones** (p. ej. 400 ml vs 1000 ml).",
            "**Diferenciar pacas y unidades**.",
            "**Detectar pacas abiertas** y contar unidades.",
            "**Detectar productos no esperados** (naranja) y **referencias desconocidas**.",
            "**Mantener memoria espacial** del recorrido para no contar dos veces el mismo producto (el mapa existe solo durante la validación y se elimina al finalizar).",
            "**Guiar al supervisor** en tiempo real con instrucciones (mensajes y colores).",
            "**Generar el consolidado** (sugerencia) al terminar la grabación.",
            "Realizar **estimaciones controladas** solo con evidencia visual suficiente y nivel de confianza.",
        ]),
        ("p", "**Límite irrenunciable:** la IA **nunca modifica la devolución** ni los datos finales; únicamente genera evidencia y recomendaciones."),
        ("h2", "13.1 Retroalimentación visual de la IA"),
        ("table", ["Color", "Significado"], [
            ["**Verde**", "Producto esperado confirmado."],
            ["**Amarillo**", "Baja confianza, revisar."],
            ["**Naranja**", "Producto encontrado que no está en la devolución."],
            ["**Rojo**", "Producto ya contado."],
            ["**Azul**", "Zona pendiente de inspección."],
        ]),
        ("h2", "13.2 Mensajes de guía"),
        ("bullets", [
            "\"Acércate al producto.\"",
            "\"Enfoca mejor.\"",
            "\"Mueve la cámara a la derecha.\"",
            "\"Zona pendiente por revisar.\"",
            "\"Posible referencia desconocida.\"",
            "\"Posible faltante detectado.\"",
        ]),
    ],
    [
        ("h1", "14. Responsabilidades del Supervisor"),
        ("bullets", [
            "Seleccionar la devolución a validar.",
            "Iniciar y finalizar la validación y la grabación.",
            "Recorrer el vehículo guiado por la IA.",
            "Revisar el consolidado generado por la IA.",
            "Ajustar cantidades y agregar/quitar líneas (con correcciones auditadas).",
            "**Tomar la decisión final** sobre la validación.",
        ]),
        ("p", "La IA **nunca reemplaza al supervisor**: la decisión final es **siempre humana**."),
    ],
    [
        ("h1", "15. Responsabilidades del Sistema"),
        ("bullets", [
            "**Importar el Excel** del ERP y crear la devolución.",
            "Conservar el **video como evidencia** de cada validación.",
            "**Registrar toda validación** y **auditar toda modificación**.",
            "**Generar el consolidado** y mantener la trazabilidad (lo esperado vs lo detectado).",
            "Soportar **operación offline** y **sincronizar** cuando haya conexión.",
            "Gestionar **usuarios, roles y permisos**.",
            "Proveer **estadísticas, videos y auditorías** al administrador.",
        ]),
    ],
    [
        ("h1", "16. Diagrama Mermaid del dominio"),
        ("h2", "16.1 Diagrama entidad-relación (del ER existente)"),
        ("code", """erDiagram
    usuario ||--o{ rol : "tiene (id_rol)"
    rol ||--o{ rol_permiso : "tiene"
    permisos ||--o{ rol_permiso : "tiene"
    usuario ||--o{ evento : "registra"
    categoria ||--o{ producto : "clasifica"
    producto ||--o{ Referencia : "tiene"
    vehiculo ||--o{ devolucion : "recibe"
    devolucion ||--o{ detalle_devolucion : "contiene"
    Referencia ||--o{ detalle_devolucion : "esperada"
    devolucion ||--o{ validacion : "es validada por"
    usuario ||--o{ validacion : "valida (supervisor)"
    validacion ||--o{ sesion_validacion : "tiene"
    sesion_validacion ||--o{ video : "evidencia"
    sesion_validacion ||--o{ resultado_ia : "analiza"
    resultado_ia ||--o{ producto_detectado : "detecta"
    Referencia ||--o{ producto_detectado : "relacionada"
    resultado_ia ||--o{ producto_no_registrado : "detecta"
    validacion ||--o{ consolidado : "genera"
    consolidado ||--o{ detalle_consolidado : "contiene"
    Referencia ||--o{ detalle_consolidado : "esperada"
    detalle_consolidado ||--o{ historial_correcion : "corrige"
    sesion_validacion ||--o{ zona_conteo : "divide"
    modelo_ia ||--o{ entrenamiento : "entrena"
    entrenamiento ||--o{ imagen_entrenamiento : "usa\""""),
        ("h2", "16.2 Diagrama de contextos delimitados"),
        ("code", """flowchart TB
    subgraph IA[Contexto: Inteligencia Artificial]
        resultado_ia
        producto_detectado
        producto_no_registrado
        modelo_ia
        entrenamiento
        imagen_entrenamiento
    end
    subgraph VAL[Contexto: Validación de Devoluciones]
        validacion
        sesion_validacion
        video
        consolidado
        detalle_consolidado
        historial_correcion
        zona_conteo
    end
    subgraph LOG[Contexto: Logística de Devoluciones]
        vehiculo
        devolucion
        detalle_devolucion
    end
    subgraph CAT[Contexto: Catálogos]
        categoria
        producto
        Referencia
        presentacion
        unidad_medida
    end
    subgraph ID[Contexto: Identidad y Acceso]
        usuario
        rol
        permisos
        rol_permiso
        evento
    end
    LOG -->|valida| VAL
    VAL -->|analiza| IA
    CAT -->|referencias| LOG
    CAT -->|referencias| VAL
    ID -->|audita| VAL"""),
        ("h2", "16.3 Diagrama de agregados"),
        ("code", """flowchart TB
    subgraph AGG_DEV[Agregado: Devolución]
        DEV[raíz: devolucion] --- DET[detalle_devolucion]
    end
    subgraph AGG_VAL[Agregado: Validación]
        V[raíz: validacion] --- SV[sesion_validacion]
        V --- CO[consolidado]
        CO --- DCO[detalle_consolidado]
        DCO --- HC[historial_correcion]
        SV --- VD[video]
        SV --- ZC[zona_conteo]
    end
    subgraph AGG_IA[Agregado: ResultadoIA]
        RI[raíz: resultado_ia] --- PD[producto_detectado]
        RI --- PNR[producto_no_registrado]
    end
    subgraph AGG_USR[Agregado: Usuario]
        U[raíz: usuario] --- R[rol]
        R --- P[permisos]
    end"""),
    ],
    [
        ("h1", "17. Recomendaciones futuras"),
        ("bullets", [
            "**Reconocimiento de referencias nuevas**: ampliar el catálogo de referencias mediante el entrenamiento supervisado de los modelos de IA.",
            "**Mejora continua**: reentrenamiento supervisado de modelos (`modelo_ia`, `entrenamiento`, `imagen_entrenamiento`) con los resultados confirmados por el supervisor como datos de retroalimentación.",
            "**Detección de daños**: extender la IA para identificar mercancía dañada durante la validación.",
            "**Optimización del recorrido**: sugerir la ruta óptima de inspección del vehículo según la memoria espacial.",
            "**Aumento progresivo de precisión**: consolidar métricas de confianza (`confianza_general`) para medir y elevar la precisión de la IA.",
            "**Integración formal con el ERP**: evolucionar de la importación por Excel a una integración API nativa.",
            "**Analítica avanzada**: explotar las estadísticas, videos y auditorías para detectar patrones de devoluciones y mejora de procesos.",
        ]),
    ],
]


# ---------------------------------------------------------------------------
# Renderizado DOCX
# ---------------------------------------------------------------------------

TOKEN_RE = re.compile(r"(\*\*.*?\*\*|`.*?`)", re.DOTALL)


def add_markdown_runs(paragraph, text):
    """Renderiza `**negrita**` y `código` dentro de un párrafo."""
    for token in TOKEN_RE.split(text):
        if not token:
            continue
        if token.startswith("**") and token.endswith("**") and len(token) > 4:
            run = paragraph.add_run(token[2:-2])
            run.bold = True
        elif token.startswith("`") and token.endswith("`") and len(token) > 2:
            run = paragraph.add_run(token[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9)
        else:
            paragraph.add_run(token)


def shade_paragraph(paragraph, fill):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def add_table(doc, header, rows):
    table = doc.add_table(rows=1, cols=len(header))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table.rows[0]
    shade_cell(hdr.cells[0], HEAD_BG)
    for i, cell in enumerate(hdr.cells):
        shade_cell(cell, HEAD_BG)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        run = p.add_run(header[i])
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(9)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            add_markdown_runs(p, value)
            for run in p.runs:
                if run.font.size is None:
                    run.font.size = Pt(9)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(2)
        add_markdown_runs(p, item)


def add_numbered(doc, items):
    for idx, item in enumerate(items, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Pt(18)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(f"{idx}. ")
        run.bold = True
        add_markdown_runs(p, item)


def add_code_block(doc, text):
    for line in text.splitlines():
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        shade_paragraph(p, CODE_BG)
        run = p.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(8.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def build_document():
    doc = Document()

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(6)

    for level in ("Heading 1", "Heading 2", "Heading 3"):
        style = doc.styles[level]
        style.font.color.rgb = ACCENT
        style.font.name = "Calibri"
        style.font.bold = True
    doc.styles["Heading 1"].font.size = Pt(15)
    doc.styles["Heading 2"].font.size = Pt(12.5)
    doc.styles["Heading 3"].font.size = Pt(11.5)

    title = doc.add_heading(TITLE, level=0)
    title.alignment = 1
    title.runs[0].font.color.rgb = ACCENT

    add_table(doc, METADATA[1], METADATA[2])

    for section in SECTIONS:
        for node in section:
            kind = node[0]
            if kind == "h1":
                doc.add_heading(node[1], level=1)
            elif kind == "h2":
                doc.add_heading(node[1], level=2)
            elif kind == "h3":
                doc.add_heading(node[1], level=3)
            elif kind == "p":
                p = doc.add_paragraph()
                add_markdown_runs(p, node[1])
            elif kind == "bullets":
                add_bullets(doc, node[1])
            elif kind == "numbered":
                add_numbered(doc, node[1])
            elif kind == "table":
                add_table(doc, node[1], node[2])
            elif kind == "code":
                add_code_block(doc, node[1])

    doc.save(OUT)
    print(f"Generated: {os.path.normpath(OUT)}")


if __name__ == "__main__":
    build_document()
