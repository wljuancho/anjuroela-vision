import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Pt, RGBColor

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "..", "documentacion", "Casos_de_Uso_Angel_Vision_v1.0.docx")

ACCENT = RGBColor(0x1F, 0x4E, 0x79)
CODE_BG = "F2F2F2"
HEAD_BG = "1F4E79"

TITLE = "Casos de Uso Angel Vision"

METADATA = ("table",
    ["Campo", "Valor"],
    [
        ["Documento", "Casos de Uso Angel Vision"],
        ["Versión", "v1.0"],
        ["Estado", "Aprobado"],
        ["Fuentes", "`Dominio_del_Negocio_Angel_Vision_v1.0.md`, `Modelo_Prisma_Angel_Vision_v1.0.md`, `Angel_Vision_Arquitectura_Funcional_IA_v1.0.docx`, `angel_vision.drawio.html`"],
        ["Última actualización", "2026-08-12"],
    ],
)


def UC(uc_id, nombre, campos, flujo, alternativos, errores, reglas):
    """Construye los nodos DOCX de un caso de uso."""
    rows = [[k, v] for k, v in campos]
    nodes = [("h3", f"{uc_id} {nombre}")]
    nodes.append(("table", ["Campo", "Descripción"], rows))
    nodes.append(("h4", "Flujo principal"))
    nodes.append(("numbered", flujo))
    nodes.append(("h4", "Flujos alternativos"))
    nodes.append(("bullets", alternativos))
    nodes.append(("h4", "Errores"))
    nodes.append(("bullets", errores))
    nodes.append(("h4", "Reglas de negocio"))
    nodes.append(("bullets", reglas))
    return nodes


SECTIONS = [
    [
        ("h1", "1. Propósito y alcance"),
        ("p", "El presente documento define de forma **canónica y completa** los casos de uso de **Angel Vision**, sistema de apoyo para la validación de devoluciones de mercancía mediante visión artificial. Cada caso de uso se documenta con un formato estándar de 16 atributos (objetivo, actores, precondiciones, postcondiciones, flujo principal, flujos alternativos, errores, reglas de negocio, eventos, tablas, servicios, módulos, API, pantallas y respuesta esperada), sirviendo como **contrato** para desarrollo, pruebas y alineación con los stakeholders."),
        ("p", "El alcance cubre **todos los casos de uso del sistema** a lo largo del ciclo de vida de una devolución: acceso, importación, preparación, validación en campo (con IA en tiempo real), consolidación, sincronización y gestión de información."),
        ("p", "**Principios rectores:**"),
        ("bullets", [
            "Angel Vision **no reemplaza al ERP**: las devoluciones provienen exclusivamente del ERP vía Excel.",
            "El sistema **no toma decisiones finales**: la IA analiza y sugiere; el supervisor siempre tiene la última decisión.",
            "La IA **nunca modifica los datos finales** de la devolución; únicamente genera evidencia y recomendaciones.",
            "El sistema **funciona sin conexión (offline-first)** y sincroniza cuando vuelve la conectividad.",
            "Toda validación queda respaldada por **evidencia en video** y toda modificación queda **auditada**.",
        ]),
    ],
    [
        ("h1", "2. Actores del sistema"),
        ("table",
            ["Actor", "Tipo", "Rol y responsabilidades"],
            [
                ["**Operador ERP**", "Humano", "Carga el Excel de devoluciones exportado desde el ERP para crear la devolución en el sistema."],
                ["**Supervisor**", "Humano", "Selecciona la devolución, inicia/finaliza la validación y la grabación, recorre el vehículo guiado por la IA, revisa y ajusta el consolidado y toma la **decisión final**."],
                ["**Administrador**", "Humano", "Consulta estadísticas, videos y auditorías; administra usuarios, roles, permisos, catálogos, vehículos, configuración y entrenamiento de modelos IA."],
                ["**Sistema**", "No humano", "Importa el Excel, crea la devolución, guarda el video como evidencia, registra auditoría, genera el consolidado y mantiene la trazabilidad."],
                ["**Microservicio IA**", "No humano", "Detecta referencias, diferencia presentaciones/pacas/unidades, detecta productos no esperados y desconocidos, mantiene memoria espacial, guía al supervisor y genera sugerencias y consolidado temporal. **Solo sugiere, nunca decide.**"],
            ],
        ),
    ],
    [
        ("h1", "3. Nota de equivalencia terminológica"),
        ("p", "En el lenguaje del negocio se habla de **\"Factura\"** para referirse al documento de devolución emitido por el ERP (factura/devolución de mercancía). En el modelo de datos de Angel Vision esta entidad se corresponde con la tabla **`devolucion`** y sus líneas **`detalle_devolucion`**."),
        ("table",
            ["Término del negocio", "Entidad del modelo"],
            [
                ["Factura", "`devolucion`"],
                ["Línea de la factura / detalle de devolución", "`detalle_devolucion`"],
                ["Importación de Factura", "Mapeo del Excel del ERP a la devolución"],
                ["Comparación Factura", "Comparación de lo detectado contra `detalle_devolucion`"],
            ],
        ),
    ],
    [
        ("h1", "4. Formato estándar de un caso de uso"),
        ("p", "Cada caso de uso del catálogo se documenta con los **16 atributos** siguientes:"),
        ("table",
            ["#", "Atributo", "Descripción"],
            [
                ["1", "**Objetivo**", "Finalidad del caso de uso en el negocio."],
                ["2", "**Actor principal**", "Actor que inicia y dirige el caso de uso."],
                ["3", "**Actores secundarios**", "Actores que participan o son notificados."],
                ["4", "**Precondiciones**", "Estado del sistema necesario para ejecutarlo."],
                ["5", "**Postcondiciones**", "Estado resultante garantizado al terminar con éxito."],
                ["6", "**Flujo principal**", "Secuencia de pasos del escenario feliz."],
                ["7", "**Flujos alternativos**", "Variaciones del flujo principal."],
                ["8", "**Errores**", "Fallos manejados y su respuesta."],
                ["9", "**Reglas de negocio**", "Reglas del dominio que aplican al caso de uso."],
                ["10", "**Eventos generados**", "Eventos de dominio publicados (persistidos en `evento`)."],
                ["11", "**Tablas involucradas**", "Tablas del modelo ER (26 tablas) que se leen/escriben."],
                ["12", "**Servicios involucrados**", "Servicios de aplicación y de dominio que intervienen."],
                ["13", "**Módulos involucrados**", "Módulos de backend, frontend, móvil y microservicio IA."],
                ["14", "**API involucrada**", "Endpoints REST/API expuestos."],
                ["15", "**Pantallas involucradas**", "Pantallas de la web (React) y de la app móvil (Flutter)."],
                ["16", "**Respuesta esperada**", "Resultado observable para el actor tras la ejecución."],
            ],
        ),
        ("p", "**Convenciones técnicas empleadas:**"),
        ("bullets", [
            "**Backend (NestJS)**: módulos `auth`, `invoices`, `returns`, `vision`, `audit`, `notifications`, `products`, `reports`, `settings`, `users`.",
            "**Frontend (React)**: pantallas bajo `apps/web` (login, validaciones, reportes, dashboard, administración, configuración).",
            "**Móvil (Flutter)**: features `authentication`, `camera`, `returns`, `scanner`, `settings`.",
            "**Microservicio IA**: `vision-ai` con engines (`detection`, `classification`, `counting`, `comparison`, `tracking`, `spatial_memory`, `quality`, `learning`, `training`, `assistant`, `inference`) y `pipelines`.",
            "**Modelo ER**: las 26 tablas del modelo existente.",
        ]),
    ],
    [
        ("h1", "5. Catálogo de casos de uso"),
        ("h2", "5.1 Acceso y Seguridad"),
        *UC("UC-01", "Login",
            [
                ["**Objetivo**", "Autenticar a un usuario (Operador ERP, Supervisor o Administrador) y abrir una sesión segura con los permisos de su rol."],
                ["**Actor principal**", "Usuario (Supervisor, Operador ERP o Administrador)."],
                ["**Actores secundarios**", "Sistema."],
                ["**Precondiciones**", "El usuario existe en `usuario` con rol y estado activo. Existe conectividad para autenticación (o credenciales válidas en caché local)."],
                ["**Postcondiciones**", "El usuario tiene una sesión activa con sus permisos (`rol_permiso`); se registra el evento de acceso en `evento`."],
                ["**Eventos generados**", "Acceso de usuario registrado como auditoría (evento de dominio)."],
                ["**Tablas involucradas**", "`usuario`, `rol`, `permisos`, `rol_permiso`, `evento`."],
                ["**Servicios involucrados**", "`AuthService`, `UsersService`, `AuditService`."],
                ["**Módulos involucrados**", "Backend: `auth`, `users`, `audit`. Web: login. Móvil: `authentication`."],
                ["**API involucrada**", "`POST /api/v1/auth/login`, `GET /api/v1/users/:id/permissions`."],
                ["**Pantallas involucradas**", "Web: Login. Móvil: `authentication/LoginScreen`."],
                ["**Respuesta esperada**", "Sesión iniciada, token de acceso emitido y redirección al rol correspondiente (web) o al listado de devoluciones (móvil)."],
            ],
            [
                "El usuario ingresa sus credenciales (usuario y contraseña) en la pantalla de login.",
                "El sistema valida las credenciales contra `usuario` y verifica el estado activo.",
                "El sistema carga el rol y sus permisos (`rol_permiso`) y emite el token de sesión.",
                "El sistema registra el evento de acceso en `evento`.",
                "El sistema redirige al usuario según su rol (web) o a la pantalla inicial de la app móvil.",
            ],
            ["**FA1 - Reintento fallido**: tras varios intentos incorrectos el sistema bloquea temporalmente la cuenta y notifica al Administrador.",
             "**FA2 - Sesión previa vigente**: el sistema reutiliza o reemplaza la sesión activa anterior.",
             "**FA3 - Primer acceso**: el sistema exige el cambio de contraseña temporal."],
            ["E1: Credenciales inválidas → \"Usuario o contraseña incorrectos\".",
             "E2: Usuario inactivo o bloqueado → \"Cuenta inactiva, contacte al administrador\".",
             "E3: Sin conectividad y sin caché válida → \"No es posible autenticar sin conexión\"."],
            ["R1: Solo usuarios con rol y permisos acceden a las funcionalidades autorizadas.",
             "R2: Toda acción de acceso queda auditada en `evento`.",
             "R3: La contraseña se almacena como hash (`password_hash`); nunca en texto plano."],
        ),
    ],
    [
        ("h2", "5.2 Importación"),
        *UC("UC-02", "Carga de Excel",
            [
                ["**Objetivo**", "Cargar el archivo Excel de devoluciones exportado desde el ERP como insumo para la importación."],
                ["**Actor principal**", "Operador ERP."],
                ["**Actores secundarios**", "Sistema."],
                ["**Precondiciones**", "El Operador ERP tiene permisos de importación. El archivo Excel fue exportado desde el ERP."],
                ["**Postcondiciones**", "El archivo queda cargado, validado estructuralmente y disponible para la importación; el Excel no queda como fuente persistente (es temporal)."],
                ["**Eventos generados**", "Carga de Excel registrada como auditoría."],
                ["**Tablas involucradas**", "`evento`."],
                ["**Servicios involucrados**", "`InvoicesService`, `ReturnsService`, `AuditService`."],
                ["**Módulos involucrados**", "Backend: `invoices`, `returns`, `audit`. Web: Importación de devoluciones."],
                ["**API involucrada**", "`POST /api/v1/invoices/excel/upload`."],
                ["**Pantallas involucradas**", "Web: Carga de Excel (módulo Importación)."],
                ["**Respuesta esperada**", "Archivo aceptado y validado, con resumen de filas y errores estructurales si los hubiera."],
            ],
            [
                "El Operador ERP selecciona el archivo Excel en la pantalla de carga.",
                "El sistema valida extensión, tamaño y estructura esperada del archivo.",
                "El sistema muestra el resumen de la carga (nombre, filas leídas, estado).",
                "El sistema registra el evento en `evento` y deja el archivo listo para importar.",
            ],
            ["**FA1 - Plantilla incorrecta**: el sistema informa qué columnas faltan o sobran.",
             "**FA2 - Reemplazo de carga**: el Operador puede cargar un nuevo Excel antes de importar."],
            ["E1: Extensión o formato no soportado → \"Formato de archivo no válido\".",
             "E2: Archivo vacío o sin datos → \"El archivo no contiene filas de datos\".",
             "E3: Columnas obligatorias ausentes → se listan las columnas requeridas."],
            ["R1: El Excel proviene exclusivamente del ERP.",
             "R2: El Excel es temporal: una vez importado, el sistema no depende de él.",
             "R3: Solo el Operador ERP con permiso puede cargar archivos."],
        ),
        *UC("UC-03", "Importación de Factura",
            [
                ["**Objetivo**", "Importar el Excel cargado y crear la **devolución** (`devolucion`) con sus líneas esperadas (`detalle_devolucion`)."],
                ["**Actor principal**", "Operador ERP."],
                ["**Actores secundarios**", "Sistema."],
                ["**Precondiciones**", "El Excel fue cargado (UC-02). El vehículo y las referencias del archivo existen o son mapeables en los catálogos."],
                ["**Postcondiciones**", "Se creó la devolución con estado Pendiente y sus detalles; se registraron las referencias desconocidas para revisión; se auditó el evento."],
                ["**Eventos generados**", "`DevolucionImportada`."],
                ["**Tablas involucradas**", "`vehiculo`, `devolucion`, `detalle_devolucion`, `Referencia`, `producto`, `categoria`, `evento`."],
                ["**Servicios involucrados**", "`InvoicesService`, `ReturnsService`, `ProductsService`, `AuditService`."],
                ["**Módulos involucrados**", "Backend: `invoices`, `returns`, `products`, `audit`. Web: Importación de devoluciones."],
                ["**API involucrada**", "`POST /api/v1/invoices/excel/import`, `GET /api/v1/invoices/:id`."],
                ["**Pantallas involucradas**", "Web: Importación de Factura (módulo Importación)."],
                ["**Respuesta esperada**", "Devolución creada con consecutivo, fecha, vehículo y detalle de líneas; resumen de importación con alertas de referencias desconocidas."],
            ],
            [
                "El Operador ERP confirma la importación del Excel cargado.",
                "El sistema crea o localiza el vehículo por placa y crea la `devolucion` con su consecutivo y fecha.",
                "El sistema crea las líneas `detalle_devolucion` mapeando cada referencia esperada y su cantidad de pacas.",
                "El sistema detecta referencias desconocidas y las marca para revisión.",
                "El sistema publica `DevolucionImportada`, audita el evento y muestra el resumen.",
            ],
            ["**FA1 - Referencia desconocida**: las líneas con códigos no existentes en `Referencia` se registran como pendientes de catálogo y se alerta al Administrador.",
             "**FA2 - Devolución duplicada**: si el consecutivo ya existe, el sistema no la duplica y alerta al Operador."],
            ["E1: Consecutivo duplicado → \"La devolución ya fue importada\".",
             "E2: Vehículo no identificable → \"No se pudo determinar la placa del vehículo\".",
             "E3: Formato de cantidades inválido → \"Cantidad de pacas inválida en la fila N\"."],
            ["R1: La devolución proviene exclusivamente del ERP vía Excel.",
             "R2: Una devolución pertenece a un vehículo identificado por placa.",
             "R3: El Excel es temporal; el sistema no depende de él tras la importación."],
        ),
    ],
    [
        ("h2", "5.3 Preparación de Validaciones"),
        *UC("UC-04", "Listado de Validaciones",
            [
                ["**Objetivo**", "Consultar las devoluciones/validaciones disponibles con filtros y estado, para seleccionar cuál validar."],
                ["**Actor principal**", "Supervisor."],
                ["**Actores secundarios**", "Sistema, Administrador."],
                ["**Precondiciones**", "Existen devoluciones importadas (UC-03). El Supervisor tiene una sesión activa."],
                ["**Postcondiciones**", "El Supervisor identifica la devolución a validar; no se modifica estado."],
                ["**Eventos generados**", "Ninguno (lectura); consultas de auditoría según política."],
                ["**Tablas involucradas**", "`devolucion`, `validacion`, `vehiculo`, `usuario`."],
                ["**Servicios involucrados**", "`ReturnsService`, `VisionService`."],
                ["**Módulos involucrados**", "Backend: `returns`, `vision`. Web: Listado de validaciones. Móvil: `returns`."],
                ["**API involucrada**", "`GET /api/v1/returns?estado=...`, `GET /api/v1/returns/:id`."],
                ["**Pantallas involucradas**", "Web: Listado de Validaciones. Móvil: `returns/ReturnListScreen`."],
                ["**Respuesta esperada**", "Listado paginado y filtrable de devoluciones con placa, consecutivo, estado y supervisor asignado."],
            ],
            [
                "El Supervisor abre el listado de validaciones.",
                "El sistema consulta las devoluciones con su estado y asignación.",
                "El sistema muestra el listado con filtros (estado, vehículo, fecha, asignado a mí).",
                "El Supervisor selecciona la devolución de interés para detallarla.",
            ],
            ["**FA1 - Filtro por \"Asignadas a mí\"**: muestra solo devoluciones asignadas al Supervisor actual.",
             "**FA2 - Sin resultados**: el sistema muestra estado vacío y sugiere ajustar filtros."],
            ["E1: Sin permisos de consulta → \"No tiene permisos para ver validaciones\".",
             "E2: Sin conectividad en modo offline → se muestra el listado desde el caché local."],
            ["R1: Solo un supervisor valida una devolución a la vez.",
             "R2: El Supervisor solo ve devoluciones que su rol le permite consultar."],
        ),
        *UC("UC-05", "Asignación de Supervisor",
            [
                ["**Objetivo**", "Asignar de forma exclusiva una devolución a un supervisor para su validación."],
                ["**Actor principal**", "Administrador (o Supervisor que toma la devolución)."],
                ["**Actores secundarios**", "Sistema, Supervisor."],
                ["**Precondiciones**", "La devolución existe y está Pendiente. El supervisor destino está activo."],
                ["**Postcondiciones**", "La devolución queda asignada al supervisor (campo `id_supervisor` de `validacion`), impidiendo otra asignación simultánea."],
                ["**Eventos generados**", "`DevolucionAsignada`."],
                ["**Tablas involucradas**", "`devolucion`, `validacion`, `usuario`, `evento`."],
                ["**Servicios involucrados**", "`ReturnsService`, `VisionService`, `UsersService`, `AuditService`, `NotificationsService`."],
                ["**Módulos involucrados**", "Backend: `returns`, `vision`, `users`, `audit`, `notifications`. Web: Asignación de validaciones. Móvil: `returns`."],
                ["**API involucrada**", "`POST /api/v1/returns/:id/assign`, `GET /api/v1/users?rol=supervisor`."],
                ["**Pantallas involucradas**", "Web: Asignación de Supervisor. Móvil: `returns/ReturnDetailScreen`."],
                ["**Respuesta esperada**", "Validación creada (estado Pendiente) asignada al supervisor; notificación enviada."],
            ],
            [
                "El Administrador selecciona una devolución Pendiente y elige al supervisor.",
                "El sistema valida que la devolución no tenga una validación activa.",
                "El sistema crea la `validacion` con `id_supervisor` y estado Pendiente.",
                "El sistema publica `DevolucionAsignada` y notifica al supervisor.",
                "El sistema audita la asignación en `evento`.",
            ],
            ["**FA1 - Autoasignación**: el Supervisor toma directamente una devolución Pendiente sin intervención del Administrador.",
             "**FA2 - Reasignación**: si la validación no ha iniciado, se puede reasignar a otro supervisor."],
            ["E1: Devolución ya asignada → \"La devolución ya está asignada a otro supervisor\".",
             "E2: Supervisor inactivo → \"El supervisor seleccionado no está activo\"."],
            ["R1: Solo un supervisor valida una devolución a la vez (exclusividad).",
             "R2: La asignación queda auditada y notificada."],
        ),
    ],
    [
        ("h2", "5.4 Validación en Campo"),
        *UC("UC-06", "Inicio de Validación",
            [
                ["**Objetivo**", "Iniciar la validación de una devolución asignada, transitando a estado En validación."],
                ["**Actor principal**", "Supervisor."],
                ["**Actores secundarios**", "Sistema, Microservicio IA."],
                ["**Precondiciones**", "La devolución está asignada al Supervisor (UC-05) y en estado Pendiente. El dispositivo móvil tiene la app activa."],
                ["**Postcondiciones**", "La `validacion` pasa a En validación; se crea la `sesion_validacion` (fecha_inicio); se notifica al sistema."],
                ["**Eventos generados**", "`ValidacionIniciada`."],
                ["**Tablas involucradas**", "`validacion`, `sesion_validacion`, `evento`."],
                ["**Servicios involucrados**", "`VisionService`, `ReturnsService`, `AuditService`."],
                ["**Módulos involucrados**", "Backend: `vision`, `returns`, `audit`. Móvil: `returns`. IA: `pipelines`."],
                ["**API involucrada**", "`POST /api/v1/returns/:id/validation/start`."],
                ["**Pantallas involucradas**", "Móvil: `returns/ValidationScreen`."],
                ["**Respuesta esperada**", "Validación iniciada, sesión creada y pantalla de grabación preparada."],
            ],
            [
                "El Supervisor selecciona la devolución asignada e inicia la validación.",
                "El sistema valida que el Supervisor sea el asignado y que la validación esté Pendiente.",
                "El sistema cambia el estado a En validación y crea la sesión de validación.",
                "El sistema publica `ValidacionIniciada` y prepara el entorno de grabación.",
            ],
            ["**FA1 - Reanudación offline**: si se perdió conexión, el Supervisor continúa desde la sesión local guardada.",
             "**FA2 - Retomar sesión anterior**: si la sesión quedó abierta por cierre de app, el sistema ofrece continuarla."],
            ["E1: No es el supervisor asignado → \"No tiene asignada esta devolución\".",
             "E2: La validación ya está en curso por otro dispositivo → se bloquea."],
            ["R1: Solo un supervisor valida una devolución a la vez.",
             "R2: La transición Pendiente → En validación se dispara con `ValidacionIniciada`."],
        ),
        *UC("UC-07", "Captura de Video",
            [
                ["**Objetivo**", "Grabar la validación física con la cámara móvil como **evidencia oficial** mientras la IA analiza en tiempo real."],
                ["**Actor principal**", "Supervisor."],
                ["**Actores secundarios**", "Sistema, Microservicio IA."],
                ["**Precondiciones**", "La validación está En validación (UC-06) y la cámara tiene permisos concedidos."],
                ["**Postcondiciones**", "Se inicia y finaliza la grabación; el video oficial se conserva asociado a la sesión (`video`); la sesión pasa a estado de procesamiento."],
                ["**Eventos generados**", "`SesionIniciada`, `SesionFinalizada`, `VideoGuardado`."],
                ["**Tablas involucradas**", "`sesion_validacion`, `video`, `validacion`, `zona_conteo`, `evento`."],
                ["**Servicios involucrados**", "`VisionService`, `VideoService` (evidencia), `AuditService`."],
                ["**Módulos involucrados**", "Backend: `vision`. Móvil: `camera`. IA: `pipelines` (ingesta de frames)."],
                ["**API involucrada**", "`POST /api/v1/vision/sessions/:id/video/start`, `.../video/stop`, `.../video/upload`."],
                ["**Pantallas involucradas**", "Móvil: `camera/CameraScreen`."],
                ["**Respuesta esperada**", "Video grabado y guardado como evidencia oficial de la sesión; se confirma su ruta y duración."],
            ],
            [
                "El Supervisor inicia la grabación en la pantalla de cámara.",
                "El sistema crea la sesión de grabación y comienza a capturar frames hacia la IA.",
                "La IA analiza en tiempo real mientras el Supervisor recorre el vehículo.",
                "El Supervisor finaliza la grabación al terminar el recorrido.",
                "El sistema guarda el video como evidencia (`VideoGuardado`) y cierra la sesión de captura.",
            ],
            ["**FA1 - Grabación interrumpida**: ante cierre de app o caída de la sesión, el sistema guarda el fragmento grabado y ofrece continuar/retomar.",
             "**FA2 - Sin espacio de almacenamiento**: el sistema advierte y sugiere liberar espacio antes de continuar."],
            ["E1: Permiso de cámara denegado → \"Se requiere acceso a la cámara\".",
             "E2: Fallo de escritura de video → \"No se pudo guardar el video; reintente\".",
             "E3: Sesión no válida → \"La sesión de validación no está activa\"."],
            ["R1: El video se conserva como evidencia de toda validación.",
             "R2: Solo existe un video oficial por sesión de validación.",
             "R3: Durante `Procesando`, la IA solo sugiere; la decisión final es del Supervisor."],
        ),
        *UC("UC-08", "Procesamiento IA",
            [
                ["**Objetivo**", "Analizar el flujo de video en tiempo real durante la grabación para detectar, clasificar y contar mercancía, guiando al supervisor."],
                ["**Actor principal**", "Microservicio IA."],
                ["**Actores secundarios**", "Sistema, Supervisor."],
                ["**Precondiciones**", "La sesión de grabación está activa (UC-07) y llegan frames desde la cámara."],
                ["**Postcondiciones**", "Se genera el `resultado_ia` de la sesión con productos detectados y confianza general; el supervisor fue guiado en tiempo real."],
                ["**Eventos generados**", "`SesionIniciada` (inicio de procesamiento), eventos de detección de los engines."],
                ["**Tablas involucradas**", "`resultado_ia`, `producto_detectado`, `producto_no_registrado`, `zona_conteo`, `sesion_validacion`, `evento`."],
                ["**Servicios involucrados**", "Engines: `detection`, `classification`, `counting`, `comparison`, `tracking`, `spatial_memory`, `quality`, `assistant`; `PipelineManager`."],
                ["**Módulos involucrados**", "IA: `vision-ai` (`app/pipelines`, `app/engines`, `app/runtime`). Móvil: `camera`."],
                ["**API involucrada**", "WebSocket/stream `ws://ai/vision/sessions/:id/frames`, `POST /api/v1/vision/sessions/:id/result`."],
                ["**Pantallas involucradas**", "Móvil: `camera/CameraScreen` (overlay de guía en tiempo real)."],
                ["**Respuesta esperada**", "Análisis en tiempo real con retroalimentación visual (verde/amarillo/naranja/rojo/azul) y mensajes de guía; resultado global al cierre."],
            ],
            [
                "El pipeline de IA recibe los frames de la sesión activa.",
                "La detección localiza objetos y referencias en cada frame.",
                "La clasificación identifica referencias y presentaciones; el conteo diferencia pacas y unidades.",
                "La memoria espacial evita el doble conteo por zona del recorrido.",
                "El asistente guía al supervisor (mensajes y colores) en tiempo real.",
                "Al cierre de la grabación, el sistema consolida el `resultado_ia` de la sesión.",
            ],
            ["**FA1 - Baja confianza**: los objetos con confianza insuficiente se marcan en amarillo para revisión.",
             "**FA2 - Estimación controlada**: cantidades ocultas en pilas homogéneas se estiman solo con evidencia visual suficiente y nivel de confianza.",
             "**FA3 - Sin conectividad**: el procesamiento se ejecuta en el dispositivo (on-device) y el resultado se sincroniza después."],
            ["E1: Frame corrupto o fuera de orden → se descarta y continúa el procesamiento.",
             "E2: Fallo del modelo → alerta de \"análisis degradado\" y el supervisor continúa con guía mínima.",
             "E3: Pérdida de frames masiva → \"Se perdieron segmentos del video; revise la grabación\"."],
            ["R1: La IA nunca decide: solo sugiere y genera evidencia.",
             "R2: Las estimaciones llevan nivel de confianza y solicitan confirmación cuando es insuficiente.",
             "R3: El mapa espacial existe solo durante la validación y se elimina al finalizar."],
        ),
        *UC("UC-09", "Detección de Productos",
            [
                ["**Objetivo**", "Detectar las referencias de mercancía presentes en el recorrido, diferenciando presentaciones, pacas y unidades."],
                ["**Actor principal**", "Microservicio IA."],
                ["**Actores secundarios**", "Sistema, Supervisor."],
                ["**Precondiciones**", "La sesión de grabación está activa y el pipeline IA está procesando (UC-08)."],
                ["**Postcondiciones**", "Se registran los `producto_detectado` de la sesión con su referencia, observación y confianza."],
                ["**Eventos generados**", "Eventos de detección de los engines (`DetectionStarted`/`DetectionCompleted`)."],
                ["**Tablas involucradas**", "`resultado_ia`, `producto_detectado`, `Referencia`, `presentacion`, `unidad_medida`, `zona_conteo`."],
                ["**Servicios involucrados**", "Engines: `detection`, `classification`, `counting`, `tracking`, `spatial_memory`."],
                ["**Módulos involucrados**", "IA: `vision-ai` (`app/engines/detection`, `classification`, `counting`, `tracking`, `spatial_memory`)."],
                ["**API involucrada**", "`ws://ai/vision/sessions/:id/detections`."],
                ["**Pantallas involucradas**", "Móvil: `camera/CameraScreen` (overlay de detección)."],
                ["**Respuesta esperada**", "Detecciones en tiempo real con bounding boxes, referencia identificada, tipo (paca/unidad) y confianza."],
            ],
            [
                "El engine de detección procesa cada frame y localiza objetos.",
                "La clasificación asigna referencia y presentación a cada objeto.",
                "El conteo diferencia pacas cerradas, pacas abiertas y unidades individuales.",
                "El seguimiento mantiene el objeto a lo largo del recorrido y la memoria espacial evita el doble conteo.",
                "El sistema registra los productos detectados en la sesión.",
            ],
            ["**FA1 - Paca abierta**: se cuentan las unidades visibles y el resultado se marca para confirmación si la confianza es baja.",
             "**FA2 - Referencia desconocida**: el objeto se marca como \"posible referencia desconocida\" para revisión manual.",
             "**FA3 - Producto ya contado**: se marca en rojo y no se vuelve a contar."],
            ["E1: Sin modelo disponible → \"El modelo de detección no está disponible\".",
             "E2: Confianza general baja → se solicita repetir el recorrido de la zona."],
            ["R1: La IA solo sugiere; toda estimación con baja confianza requiere confirmación.",
             "R2: El conteo evita dobles por memoria espacial (mapa temporal de la validación)."],
        ),
        *UC("UC-10", "Comparación Factura",
            [
                ["**Objetivo**", "Comparar lo detectado por la IA contra lo esperado en la factura (detalle_devolucion) para identificar coincidencias, faltantes y sobrantes."],
                ["**Actor principal**", "Microservicio IA."],
                ["**Actores secundarios**", "Sistema, Supervisor."],
                ["**Precondiciones**", "Existen detecciones registradas (UC-09) y la devolución con su `detalle_devolucion` (UC-03)."],
                ["**Postcondiciones**", "Se genera el resultado de la comparación por referencia (esperado vs detectado) para la revisión del supervisor."],
                ["**Eventos generados**", "`ConsolidadoGenerado` (cuando se materializa en consolidado temporal)."],
                ["**Tablas involucradas**", "`detalle_devolucion`, `producto_detectado`, `resultado_ia`, `Referencia`, `consolidado`, `detalle_consolidado`."],
                ["**Servicios involucrados**", "Engine `comparison`; `VisionService`; `ReturnsService`."],
                ["**Módulos involucrados**", "IA: `vision-ai` (`app/engines/comparison`). Backend: `vision`, `returns`."],
                ["**API involucrada**", "`GET /api/v1/vision/sessions/:id/comparison`."],
                ["**Pantallas involucradas**", "Móvil: `returns/ComparisonScreen`."],
                ["**Respuesta esperada**", "Tabla de comparación por referencia con cantidades esperadas vs detectadas, diferencia y estado (coincide, faltante, sobrante, no esperado)."],
            ],
            [
                "El sistema consolida las detecciones de la sesión.",
                "El engine de comparación cruza cada detección contra el `detalle_devolucion`.",
                "El sistema clasifica cada referencia: coincide, faltante, sobrante o no esperado.",
                "El sistema presenta la comparación al Supervisor para su revisión.",
            ],
            ["**FA1 - Faltante detectado**: la IA alerta sobre una posible falta de producto esperado.",
             "**FA2 - Sobrante**: cantidad detectada mayor a la esperada → pasa a revisión del Supervisor.",
             "**FA3 - Producto no esperado**: ver UC-11."],
            ["E1: Devolución sin detalle → \"La devolución no tiene líneas para comparar\".",
             "E2: Sin resultado de IA → \"El análisis de la sesión no está disponible\"."],
            ["R1: La comparación genera una sugerencia; la decisión final es del Supervisor.",
             "R2: La comparación se basa en `detalle_devolucion` (cantidad de pacas esperadas)."],
        ),
        *UC("UC-11", "Productos No Registrados",
            [
                ["**Objetivo**", "Gestionar los productos encontrados que no estaban en la factura (devolución), permitiendo agregarlos al consolidado con confirmación del supervisor."],
                ["**Actor principal**", "Supervisor."],
                ["**Actores secundarios**", "Sistema, Microservicio IA."],
                ["**Precondiciones**", "La IA detectó un producto no esperado (marcado en naranja) durante el procesamiento (UC-09)."],
                ["**Postcondiciones**", "El producto queda registrado en `producto_no_registrado` y, si el supervisor confirma, se agrega al consolidado."],
                ["**Eventos generados**", "`CorreccionRegistrada` (al confirmar el ajuste) y eventos de detección."],
                ["**Tablas involucradas**", "`producto_no_registrado`, `resultado_ia`, `consolidado`, `detalle_consolidado`, `historial_correcion`, `evento`."],
                ["**Servicios involucrados**", "`VisionService`, `ReturnsService`, `AuditService`."],
                ["**Módulos involucrados**", "Backend: `vision`, `returns`, `audit`. Móvil: `returns`."],
                ["**API involucrada**", "`GET /api/v1/vision/sessions/:id/unregistered`, `POST /api/v1/returns/:id/consolidado/line`."],
                ["**Pantallas involucradas**", "Móvil: `returns/ComparisonScreen`, `returns/UnregisteredProductsScreen`."],
                ["**Respuesta esperada**", "Producto no registrado listado con imagen y nombre detectado; confirmación del supervisor para agregarlo al consolidado."],
            ],
            [
                "La IA detecta un producto que no está en `detalle_devolucion` y lo marca en naranja.",
                "El sistema lo registra en `producto_no_registrado` con imagen y nombre detectado.",
                "El sistema lo presenta al Supervisor para revisión.",
                "El Supervisor confirma o descarta el producto.",
                "Si confirma, el sistema agrega la línea al consolidado y audita la corrección.",
            ],
            ["**FA1 - Referencia catalogada**: si el producto no esperado corresponde a una referencia existente, se agrega con esa referencia.",
             "**FA2 - Producto descartado**: el Supervisor lo descarta y no se incluye en el consolidado."],
            ["E1: Imagen de evidencia no disponible → se solicita captura del producto.",
             "E2: Consolidado finalizado → \"No se pueden agregar productos a un consolidado finalizado\"."],
            ["R1: Los productos no esperados pueden agregarse al consolidado, con confirmación del supervisor.",
             "R2: La IA solo sugiere; el alta en el consolidado requiere decisión humana."],
        ),
        *UC("UC-12", "Corrección Manual",
            [
                ["**Objetivo**", "Permitir que el Supervisor ajuste manualmente cantidades y referencias del consolidado, dejando registro auditado del cambio."],
                ["**Actor principal**", "Supervisor."],
                ["**Actores secundarios**", "Sistema."],
                ["**Precondiciones**", "Existe un consolidado en edición (temporal) con líneas a revisar."],
                ["**Postcondiciones**", "La corrección queda registrada en `historial_correcion` (cantidad original y modificada) y el consolidado refleja el ajuste."],
                ["**Eventos generados**", "`CorreccionRegistrada`."],
                ["**Tablas involucradas**", "`consolidado`, `detalle_consolidado`, `historial_correcion`, `evento`."],
                ["**Servicios involucrados**", "`ReturnsService`, `VisionService`, `AuditService`."],
                ["**Módulos involucrados**", "Backend: `returns`, `vision`, `audit`. Móvil: `returns`."],
                ["**API involucrada**", "`PATCH /api/v1/returns/:id/consolidado/line/:lineId`."],
                ["**Pantallas involucradas**", "Móvil: `returns/ConsolidatedScreen`."],
                ["**Respuesta esperada**", "Línea ajustada con historial de corrección visible (original → modificado)."],
            ],
            [
                "El Supervisor revisa el consolidado temporal línea por línea.",
                "El Supervisor modifica la cantidad de una referencia.",
                "El sistema valida el nuevo valor contra las reglas de negocio.",
                "El sistema registra la corrección en `historial_correcion` y actualiza el detalle.",
                "El sistema publica `CorreccionRegistrada` y audita el cambio.",
            ],
            ["**FA1 - Corrección en cadena**: múltiples ajustes sobre la misma línea quedan en el historial.",
             "**FA2 - Deshacer corrección**: el Supervisor restaura el valor de un punto anterior del historial."],
            ["E1: Valor inválido (negativo o no numérico) → \"Cantidad inválida\".",
             "E2: Consolidado finalizado → \"El consolidado ya fue finalizado\"."],
            ["R1: Toda modificación queda auditada (`historial_correcion`, `evento`).",
             "R2: El Supervisor tiene la última decisión sobre el consolidado."],
        ),
        *UC("UC-13", "Guardar Consolidado",
            [
                ["**Objetivo**", "Generar y guardar el consolidado de la validación con las cantidades esperadas por referencia."],
                ["**Actor principal**", "Sistema (con base en la sugerencia de la IA)."],
                ["**Actores secundarios**", "Supervisor, Microservicio IA."],
                ["**Precondiciones**", "La grabación finalizó (UC-07) y existe el resultado de la comparación (UC-10)."],
                ["**Postcondiciones**", "Se crea/actualiza el `consolidado` con sus `detalle_consolidado` (estado temporal o final)."],
                ["**Eventos generados**", "`ConsolidadoGenerado`."],
                ["**Tablas involucradas**", "`consolidado`, `detalle_consolidado`, `validacion`, `Referencia`, `evento`."],
                ["**Servicios involucrados**", "`ReturnsService`, `VisionService`, `AuditService`."],
                ["**Módulos involucrados**", "Backend: `returns`, `vision`, `audit`. Móvil: `returns`."],
                ["**API involucrada**", "`POST /api/v1/returns/:id/consolidado`, `GET /api/v1/returns/:id/consolidado`."],
                ["**Pantallas involucradas**", "Móvil: `returns/ConsolidatedScreen`."],
                ["**Respuesta esperada**", "Consolidado guardado (temporal) listo para revisión y ajustes del Supervisor."],
            ],
            [
                "La IA genera la propuesta de consolidado al finalizar el recorrido.",
                "El sistema crea el `consolidado` (estado temporal) con sus líneas esperadas.",
                "El sistema publica `ConsolidadoGenerado`.",
                "El Supervisor revisa el consolidado para ajustes (UC-12) o para finalizar (UC-14).",
            ],
            ["**FA1 - Guardado automático offline**: el consolidado se guarda localmente y se marca para sincronizar.",
             "**FA2 - Regeneración**: si el Supervisor repite el recorrido, el sistema regenera la propuesta."],
            ["E1: Sin detalle de devolución → \"No hay líneas para consolidar\".",
             "E2: Error de persistencia → \"No se pudo guardar el consolidado; reintente\"."],
            ["R1: El consolidado puede ser temporal o final; solo el Supervisor lo finaliza.",
             "R2: La IA genera sugerencia; el consolidado final refleja la decisión humana."],
        ),
        *UC("UC-14", "Finalizar Validación",
            [
                ["**Objetivo**", "Cerrar la validación con la decisión final del supervisor, transicionando el estado a Finalizada."],
                ["**Actor principal**", "Supervisor."],
                ["**Actores secundarios**", "Sistema, Microservicio IA."],
                ["**Precondiciones**", "El consolidado fue revisado y ajustado (UC-12/UC-13); el video fue guardado."],
                ["**Postcondiciones**", "La `validacion` pasa a Finalizada; la sesión queda cerrada; el consolidado queda definitivo y auditado."],
                ["**Eventos generados**", "`ValidacionFinalizada`."],
                ["**Tablas involucradas**", "`validacion`, `sesion_validacion`, `consolidado`, `detalle_consolidado`, `evento`."],
                ["**Servicios involucrados**", "`VisionService`, `ReturnsService`, `AuditService`, `NotificationsService`."],
                ["**Módulos involucrados**", "Backend: `vision`, `returns`, `audit`, `notifications`. Móvil: `returns`."],
                ["**API involucrada**", "`POST /api/v1/returns/:id/validation/finish`."],
                ["**Pantallas involucradas**", "Móvil: `returns/ValidationScreen`, `returns/ConsolidatedScreen`."],
                ["**Respuesta esperada**", "Validación finalizada con consolidado definitivo; notificación a administración y evidencia completa."],
            ],
            [
                "El Supervisor confirma la finalización de la validación.",
                "El sistema valida que exista video, sesión cerrada y consolidado revisado.",
                "El sistema marca la validación como Finalizada y el consolidado como definitivo.",
                "El sistema publica `ValidacionFinalizada`, audita y notifica.",
            ],
            ["**FA1 - Finalización pendiente de sincronización**: la validación se cierra localmente y sincroniza después.",
             "**FA2 - Retorno a revisión**: si faltan correcciones, el sistema devuelve a edición."],
            ["E1: Falta evidencia de video → \"No se puede finalizar sin evidencia de video\".",
             "E2: Consolidado sin revisar → \"Revise el consolidado antes de finalizar\"."],
            ["R1: La salida a Finalizada requiere la decisión del supervisor.",
             "R2: Toda validación queda registrada con evidencia y auditoría.",
             "R3: La transición Procesando → Finalizada se dispara con `ValidacionFinalizada`."],
        ),
        *UC("UC-15", "Sincronización de Datos",
            [
                ["**Objetivo**", "Sincronizar los datos generados offline (validación, video, consolidado, correcciones) con el servidor al recuperar conectividad."],
                ["**Actor principal**", "Sistema."],
                ["**Actores secundarios**", "Supervisor."],
                ["**Precondiciones**", "Existen datos locales pendientes de sincronización (validación offline)."],
                ["**Postcondiciones**", "Los datos locales se envían al servidor; la validación pasa a Sincronizada y los datos quedan disponibles para administración."],
                ["**Eventos generados**", "`ValidacionSincronizada`."],
                ["**Tablas involucradas**", "`validacion`, `sesion_validacion`, `video`, `consolidado`, `detalle_consolidado`, `historial_correcion`, `resultado_ia`, `evento`."],
                ["**Servicios involucrados**", "`SyncService` (cola de sincronización), `VisionService`, `ReturnsService`, `AuditService`."],
                ["**Módulos involucrados**", "Backend: `vision`, `returns`, `audit`. Móvil: `returns` (sync local Hive)."],
                ["**API involucrada**", "`POST /api/v1/sync/validations`, `GET /api/v1/sync/pending`."],
                ["**Pantallas involucradas**", "Móvil: `returns/ReturnListScreen` (indicador de sincronización)."],
                ["**Respuesta esperada**", "Pendientes sincronizados con confirmación; validaciones locales marcadas como Sincronizadas."],
            ],
            [
                "El dispositivo detecta conectividad recuperada.",
                "El sistema encola y envía los datos locales pendientes al servidor.",
                "El servidor valida e integra la validación, video y consolidado.",
                "El sistema publica `ValidacionSincronizada` y marca el estado local como sincronizado.",
            ],
            ["**FA1 - Conflicto de datos**: si hay divergencias con el servidor, el sistema conserva la versión humana/auditada y lo notifica.",
             "**FA2 - Sincronización parcial**: los elementos que fallan se reencolan sin bloquear al resto."],
            ["E1: Sin conectividad → \"Se reintentará cuando haya conexión\".",
             "E2: Error de integridad → \"Datos locales inválidos; contacte al administrador\"."],
            ["R1: El sistema funciona offline-first y sincroniza al recuperar Internet.",
             "R2: La transición Finalizada → Sincronizada se dispara con la sincronización."],
        ),
    ],
    [
        ("h2", "5.5 Información y Gestión"),
        *UC("UC-16", "Reportes",
            [
                ["**Objetivo**", "Generar reportes de validaciones, correcciones, conciliaciones y desempeño para la gestión del negocio."],
                ["**Actor principal**", "Administrador."],
                ["**Actores secundarios**", "Sistema."],
                ["**Precondiciones**", "El Administrador tiene permisos de consulta de reportes y existen datos de validaciones."],
                ["**Postcondiciones**", "Se entrega el reporte solicitado en el formato indicado (pantalla, exportación)."],
                ["**Eventos generados**", "Consulta auditada en `evento`."],
                ["**Tablas involucradas**", "`devolucion`, `validacion`, `sesion_validacion`, `consolidado`, `detalle_consolidado`, `historial_correcion`, `resultado_ia`, `usuario`, `evento`."],
                ["**Servicios involucrados**", "`ReportsService`, `ReturnsService`, `AuditService`."],
                ["**Módulos involucrados**", "Backend: `reports`, `returns`, `audit`. Web: Reportes."],
                ["**API involucrada**", "`GET /api/v1/reports/validations`, `GET /api/v1/reports/corrections`, `GET /api/v1/reports/reconciliation`."],
                ["**Pantallas involucradas**", "Web: Reportes (validaciones, correcciones, conciliaciones)."],
                ["**Respuesta esperada**", "Reporte con filtros, métricas y exportación (CSV/PDF) según el tipo seleccionado."],
            ],
            [
                "El Administrador selecciona el tipo de reporte y los filtros (fecha, vehículo, supervisor).",
                "El sistema consulta los datos y calcula las métricas del reporte.",
                "El sistema presenta el reporte en pantalla y permite su exportación.",
                "El sistema audita la consulta en `evento`.",
            ],
            ["**FA1 - Exportación**: el Administrador descarga el reporte en CSV o PDF.",
             "**FA2 - Programación**: el reporte se genera automáticamente según un calendario configurado."],
            ["E1: Sin datos para los filtros → \"No hay información para los criterios seleccionados\".",
             "E2: Sin permisos → \"No tiene permisos para generar reportes\"."],
            ["R1: Solo el Administrador consulta reportes.",
             "R2: Toda consulta de información sensible queda auditada."],
        ),
        *UC("UC-17", "Dashboard",
            [
                ["**Objetivo**", "Mostrar estadísticas en tiempo real de las validaciones (estado, volumen, desempeño) al Administrador."],
                ["**Actor principal**", "Administrador."],
                ["**Actores secundarios**", "Sistema."],
                ["**Precondiciones**", "El Administrador tiene sesión activa y existen datos de validaciones."],
                ["**Postcondiciones**", "El Dashboard refleja las métricas actualizadas; no se modifican datos."],
                ["**Eventos generados**", "Consulta auditada en `evento` (según política)."],
                ["**Tablas involucradas**", "`devolucion`, `validacion`, `sesion_validacion`, `consolidado`, `resultado_ia`, `evento`."],
                ["**Servicios involucrados**", "`ReportsService`, `ReturnsService`, `VisionService`."],
                ["**Módulos involucrados**", "Backend: `reports`, `returns`, `vision`. Web: Dashboard."],
                ["**API involucrada**", "`GET /api/v1/dashboard/summary`, `GET /api/v1/dashboard/trend`."],
                ["**Pantallas involucradas**", "Web: Dashboard."],
                ["**Respuesta esperada**", "Tarjetas de KPIs (validaciones por estado, devoluciones importadas, correcciones) y gráficas de tendencia."],
            ],
            [
                "El Administrador abre el Dashboard.",
                "El sistema calcula los KPIs y las tendencias de las validaciones.",
                "El sistema presenta las métricas en tarjetas y gráficas.",
                "El sistema refresca los datos periódicamente.",
            ],
            ["**FA1 - Filtros por período o vehículo**: el Dashboard se ajusta a los criterios seleccionados.",
             "**FA2 - Notificaciones**: se destacan validaciones que requieren revisión o sincronización pendiente."],
            ["E1: Servicio de métricas no disponible → \"No se pudieron cargar las estadísticas\".",
             "E2: Sin datos → el Dashboard muestra valores en cero."],
            ["R1: El Dashboard es informativo; no permite modificar datos.",
             "R2: El Administrador consulta estadísticas de validaciones, videos y auditorías."],
        ),
        *UC("UC-18", "Administración",
            [
                ["**Objetivo**", "Administrar usuarios, roles y permisos, así como los catálogos (productos, categorías, referencias, presentaciones, unidades de medida) y vehículos."],
                ["**Actor principal**", "Administrador."],
                ["**Actores secundarios**", "Sistema."],
                ["**Precondiciones**", "El Administrador tiene permisos de administración."],
                ["**Postcondiciones**", "Usuarios, roles, permisos, catálogos o vehículos creados/modificados/desactivados según la operación; cambios auditados."],
                ["**Eventos generados**", "Eventos de auditoría por cada operación de administración."],
                ["**Tablas involucradas**", "`usuario`, `rol`, `permisos`, `rol_permiso`, `categoria`, `producto`, `Referencia`, `presentacion`, `unidad_medida`, `vehiculo`, `evento`."],
                ["**Servicios involucrados**", "`UsersService`, `AuthService`, `ProductsService`, `AuditService`."],
                ["**Módulos involucrados**", "Backend: `users`, `auth`, `products`, `audit`. Web: Administración."],
                ["**API involucrada**", "`GET/POST/PATCH /api/v1/users`, `.../roles`, `.../permissions`, `.../products`, `.../categorias`, `.../referencias`, `.../vehiculos`."],
                ["**Pantallas involucradas**", "Web: Administración (usuarios, roles, permisos, catálogos, vehículos)."],
                ["**Respuesta esperada**", "CRUD de la entidad administrada con confirmación y auditoría registrada."],
            ],
            [
                "El Administrador selecciona el dominio a administrar (usuarios, roles, catálogos o vehículos).",
                "El sistema lista las entidades existentes.",
                "El Administrador crea, edita o desactiva registros según corresponda.",
                "El sistema valida, persiste y audita cada operación en `evento`.",
            ],
            ["**FA1 - Desactivación de usuario**: el usuario pasa a inactivo sin eliminarlo (conserva historial).",
             "**FA2 - Alta masiva de catálogos**: importación de referencias/productos desde plantilla."],
            ["E1: Referencia duplicada → \"La referencia ya existe\".",
             "E2: Rol en uso → \"No se puede eliminar un rol con usuarios asignados\".",
             "E3: Sin permisos → \"No tiene permisos de administración\"."],
            ["R1: Solo el Administrador administra usuarios, roles, permisos, catálogos y vehículos.",
             "R2: Toda operación de administración queda auditada."],
        ),
        *UC("UC-19", "Configuración",
            [
                ["**Objetivo**", "Gestionar la configuración del sistema: parámetros generales, umbrales de confianza de la IA y comportamiento de sincronización."],
                ["**Actor principal**", "Administrador."],
                ["**Actores secundarios**", "Sistema, Microservicio IA."],
                ["**Precondiciones**", "El Administrador tiene permisos de configuración."],
                ["**Postcondiciones**", "Los parámetros configurados quedan persistidos y aplicados; cambios auditados."],
                ["**Eventos generados**", "Eventos de auditoría de configuración."],
                ["**Tablas involucradas**", "`evento` (y configuración persistida según modelo existente)."],
                ["**Servicios involucrados**", "`SettingsService`, `AuditService`, servicios de engines (umbrales)."],
                ["**Módulos involucrados**", "Backend: `settings`, `audit`. Web: Configuración. Móvil: `settings`. IA: `config` (umbrales de engines)."],
                ["**API involucrada**", "`GET/PATCH /api/v1/settings`, `GET /api/v1/settings/ai`."],
                ["**Pantallas involucradas**", "Web: Configuración. Móvil: `settings/SettingsScreen`."],
                ["**Respuesta esperada**", "Parámetros actualizados y aplicados con confirmación."],
            ],
            [
                "El Administrador abre la configuración del sistema.",
                "El sistema muestra los parámetros actuales (generales y de IA).",
                "El Administrador modifica los valores requeridos.",
                "El sistema valida, persiste, aplica y audita los cambios.",
            ],
            ["**FA1 - Umbrales por engine**: se ajusta el umbral de confianza de detección/clasificación/conteo.",
             "**FA2 - Restauración de valores**: el Administrador restaura valores por defecto."],
            ["E1: Valor fuera de rango → \"El umbral debe estar entre 0 y 1\".",
             "E2: Configuración en uso → \"No se puede cambiar este parámetro con validaciones activas\"."],
            ["R1: Solo el Administrador configura el sistema.",
             "R2: La configuración de la IA no cambia el principio de que la IA solo sugiere."],
        ),
        *UC("UC-20", "Entrenamiento IA",
            [
                ["**Objetivo**", "Entrenar y mejorar los modelos de visión de la IA mediante imágenes etiquetadas, generando nuevas versiones de modelo."],
                ["**Actor principal**", "Administrador."],
                ["**Actores secundarios**", "Sistema, Microservicio IA."],
                ["**Precondiciones**", "Existen imágenes etiquetadas (`imagen_entrenamiento`) y un `modelo_ia` de base."],
                ["**Postcondiciones**", "Se ejecuta un `entrenamiento` sobre el modelo, se registran sus métricas y queda disponible una nueva versión."],
                ["**Eventos generados**", "Eventos de entrenamiento (inicio/fin) del engine `training`."],
                ["**Tablas involucradas**", "`modelo_ia`, `entrenamiento`, `imagen_entrenamiento`, `evento`."],
                ["**Servicios involucrados**", "Engine `training`, engine `learning`; `SettingsService`, `AuditService`."],
                ["**Módulos involucrados**", "IA: `vision-ai` (`app/engines/training`, `learning`, `models`). Backend: `settings`, `audit`. Web: Entrenamiento IA."],
                ["**API involucrada**", "`POST /api/v1/ai/training`, `GET /api/v1/ai/models`, `POST /api/v1/ai/models/:id/train`."],
                ["**Pantallas involucradas**", "Web: Entrenamiento IA (modelos, entrenamientos, imágenes)."],
                ["**Respuesta esperada**", "Entrenamiento ejecutado con estado, cantidad de imágenes y métricas; nueva versión de modelo disponible."],
            ],
            [
                "El Administrador selecciona el modelo a entrenar y el conjunto de imágenes etiquetadas.",
                "El sistema valida las imágenes y crea el registro de `entrenamiento`.",
                "El pipeline de entrenamiento ejecuta el entrenamiento con métricas.",
                "El sistema actualiza el `modelo_ia` (versión y fecha) y audita el evento.",
                "El sistema publica el nuevo modelo como disponible para inferencia.",
            ],
            ["**FA1 - Entrenamiento supervisado**: las correcciones del supervisor en campo se usan como retroalimentación para futuras versiones.",
             "**FA2 - Validación de calidad**: el engine `quality` evalúa el modelo antes de publicarlo."],
            ["E1: Sin imágenes suficientes → \"Se requieren al menos N imágenes etiquetadas\".",
             "E2: Etiquetas inválidas → \"Hay imágenes con etiquetas inconsistentes\".",
             "E3: Entrenamiento fallido → \"El entrenamiento no completó; revise el dataset\"."],
            ["R1: El entrenamiento mejora la capacidad de la IA para sugerir, no su autoridad para decidir.",
             "R2: Todo entrenamiento queda registrado en `entrenamiento` y `modelo_ia`."],
        ),
        *UC("UC-21", "Auditoría y Trazabilidad",
            [
                ["**Objetivo**", "Registrar y consultar la trazabilidad completa de las acciones y eventos del sistema para auditoría."],
                ["**Actor principal**", "Administrador."],
                ["**Actores secundarios**", "Sistema."],
                ["**Precondiciones**", "Existen eventos registrados en `evento` (acciones de usuarios y del sistema)."],
                ["**Postcondiciones**", "La consulta de auditoría se entrega con los eventos filtrados; no se modifica la bitácora."],
                ["**Eventos generados**", "Consulta de auditoría registrada (si aplica política)."],
                ["**Tablas involucradas**", "`evento`, `usuario`, `rol`."],
                ["**Servicios involucrados**", "`AuditService`, `UsersService`."],
                ["**Módulos involucrados**", "Backend: `audit`, `users`. Web: Auditoría."],
                ["**API involucrada**", "`GET /api/v1/audit/events`, `GET /api/v1/audit/events/:id`."],
                ["**Pantallas involucradas**", "Web: Auditoría y Trazabilidad."],
                ["**Respuesta esperada**", "Bitácora paginada y filtrable (usuario, acción, fecha) con detalle de cada evento."],
            ],
            [
                "El Administrador abre la bitácora de auditoría.",
                "El sistema consulta los eventos de `evento` con filtros (usuario, acción, rango de fechas).",
                "El sistema presenta el detalle de cada evento (quién, qué, cuándo).",
                "El Administrador profundiza en un evento específico.",
            ],
            ["**FA1 - Trazabilidad de una validación**: se consultan todos los eventos de una devolución/validación.",
             "**FA2 - Exportación de la bitácora**: descarga del historial en formato tabular."],
            ["E1: Sin eventos para el filtro → \"No hay eventos para los criterios seleccionados\".",
             "E2: Sin permisos → \"No tiene permisos de auditoría\"."],
            ["R1: Toda validación queda registrada y toda modificación auditada.",
             "R2: La bitácora `evento` es de solo lectura para consulta; solo el sistema la escribe."],
        ),
    ],
    [
        ("h1", "6. Diagramas"),
        ("h2", "6.1 Flujo general del sistema"),
        ("code", """flowchart LR
    ERP[ERP] -->|Excel| OP[Operador ERP]
    OP -->|Carga Excel UC-02| IMP[Importación Factura UC-03]
    IMP -->|DevolucionImportada| LISTA[Listado Validaciones UC-04]
    LISTA --> ASIG[Asignación Supervisor UC-05]
    ASIG --> INICIO[Inicio Validación UC-06]
    INICIO --> GRAB[Captura de Video UC-07]
    GRAB -->|SesionIniciada| IA[Procesamiento IA UC-08]
    IA --> DET[Detección Productos UC-09]
    DET --> COMP[Comparación Factura UC-10]
    COMP --> NOREG[Productos No Registrados UC-11]
    NOREG --> CORR[Corrección Manual UC-12]
    CORR --> CONS[Guardar Consolidado UC-13]
    CONS --> FIN[Finalizar Validación UC-14]
    FIN -->|ValidacionFinalizada| SYNC[Sincronización UC-15]
    SYNC --> GEST[Información y Gestión UC-16..UC-21]"""),
        ("h2", "6.2 Flujo por agrupación"),
        ("code", """flowchart TD
    subgraph Importación
        C[UC-02 Carga Excel] --> I[UC-03 Importación Factura]
    end
    subgraph Preparación
        L[UC-04 Listado Validaciones] --> A[UC-05 Asignación Supervisor]
    end
    subgraph Validación en Campo
        V[UC-06 Inicio Validación] --> R[UC-07 Captura Video]
        R --> P[UC-08 Procesamiento IA]
        P --> D[UC-09 Detección Productos]
        D --> CF[UC-10 Comparación Factura]
        CF --> N[UC-11 Productos No Registrados]
        N --> M[UC-12 Corrección Manual]
        M --> G[UC-13 Guardar Consolidado]
        G --> F[UC-14 Finalizar Validación]
        F --> S[UC-15 Sincronización]
    end
    subgraph Información y Gestión
        RP[UC-16 Reportes]
        DB[UC-17 Dashboard]
        AD[UC-18 Administración]
        CG[UC-19 Configuración]
        EN[UC-20 Entrenamiento IA]
        AU[UC-21 Auditoría]
    end
    I --> L
    A --> V
    S --> DB
    F --> RP"""),
        ("h2", "6.3 Máquina de estados de la validación"),
        ("code", """stateDiagram-v2
    [*] --> Pendiente: Excel importado (DevolucionImportada)
    Pendiente --> EnValidacion: Supervisor selecciona (ValidacionIniciada)
    EnValidacion --> Procesando: Inicia grabación (SesionIniciada)
    Procesando --> Procesando: IA detecta/guía en tiempo real
    Procesando --> Finalizada: Finaliza grabación y consolidado (ValidacionFinalizada)
    Finalizada --> Sincronizada: Sincronización con servidor
    Sincronizada --> [*]"""),
        ("p", "Nota: durante `Procesando` la IA solo sugiere; la salida a `Finalizada` siempre requiere la decisión del supervisor."),
    ],
    [
        ("h1", "7. Trazabilidad"),
        ("p", "Los casos de uso se vinculan con el dominio documentado (`Dominio_del_Negocio_Angel_Vision_v1.0.md`), los bounded contexts y las 26 tablas del modelo ER:"),
        ("table",
            ["Grupo", "Casos de uso", "Bounded context principal", "Agregado principal"],
            [
                ["Acceso y Seguridad", "UC-01", "Identidad y Acceso", "Usuario"],
                ["Importación", "UC-02, UC-03", "Logística de Devoluciones", "Devolución"],
                ["Preparación de Validaciones", "UC-04, UC-05", "Logística de Devoluciones / Validación", "Devolución / Validación"],
                ["Validación en Campo", "UC-06..UC-15", "Validación de Devoluciones / Inteligencia Artificial", "Validación / ResultadoIA"],
                ["Información y Gestión", "UC-16..UC-21", "Identidad y Acceso / Catálogos / Validación", "Usuario / Validación"],
            ],
        ),
        ("p", "**Eventos de dominio reutilizados:** `DevolucionImportada`, `DevolucionAsignada`, `ValidacionIniciada`, `SesionIniciada`, `SesionFinalizada`, `VideoGuardado`, `ConsolidadoGenerado`, `CorreccionRegistrada`, `ValidacionFinalizada`, `ValidacionSincronizada` (todos persistidos en la tabla `evento`)."),
    ],
]


# ---------------------------------------------------------------------------
# Renderizado DOCX
# ---------------------------------------------------------------------------

TOKEN_RE = __import__("re").compile(r"(\*\*.*?\*\*|`.*?`)", __import__("re").DOTALL)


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


def add_toc(doc):
    doc.add_heading("Tabla de contenido", level=1)
    add_bullets(doc, [
        "1. Propósito y alcance",
        "2. Actores del sistema",
        "3. Nota de equivalencia terminológica",
        "4. Formato estándar de un caso de uso",
        "5. Catálogo de casos de uso (UC-01 a UC-21)",
        "6. Diagramas (flujo general, por agrupación y máquina de estados)",
        "7. Trazabilidad",
    ])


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

    add_toc(doc)

    for section in SECTIONS:
        for node in section:
            kind = node[0]
            if kind == "h1":
                doc.add_heading(node[1], level=1)
            elif kind == "h2":
                doc.add_heading(node[1], level=2)
            elif kind == "h3":
                doc.add_heading(node[1], level=3)
            elif kind == "h4":
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(6)
                run = p.add_run(node[1])
                run.bold = True
                run.font.color.rgb = ACCENT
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
