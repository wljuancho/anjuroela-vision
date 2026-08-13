# Dominio del Negocio Angel Vision

| Campo | Valor |
| --- | --- |
| **Documento** | Dominio del Negocio Angel Vision |
| **Versión** | v1.1 |
| **Estado** | Aprobado |
| **Fuentes** | `Angel_Vision_Dominio_del_Negocio_v1.0.docx`, `AV-DOC-004_Modelo_del_Dominio_Angel_Vision_v1.0.docx`, `Angel_Vision_Arquitectura_Funcional_IA_v1.0.docx`, `angel_vision.drawio.html` |
| **Última actualización** | 2026-08-13 |
| **Historial** | v1.0 (2026-08-06): documento canónico inicial. v1.1 (2026-08-13): alineación de reglas de negocio (intentos temporales de grabación y video oficial único, IA en tiempo real que nunca decide, memoria espacial temporal, inferencia controlada, pacas vs unidades, productos no esperados/desconocidos, resultado temporal vs consolidado final, offline-first). |

---

## 1. Objetivo del negocio

Angel Vision es un **sistema de apoyo** para la validación de devoluciones de mercancía mediante **visión artificial**. El sistema:

- Asiste al supervisor durante la validación física de devoluciones usando una cámara y análisis de IA en tiempo real.
- **No reemplaza al ERP**: las facturas y devoluciones provienen de un sistema externo y el sistema únicamente importa el Excel exportado.
- **No toma decisiones finales**: la IA analiza y sugiere; el supervisor siempre tiene la última decisión.
- **No modifica los datos finales por sí mismo**: la IA únicamente genera evidencia y recomendaciones.

El valor del negocio es reducir el error humano, acelerar la validación y garantizar **evidencia en video** de cada devolución, manteniendo el control humano como principio irrenunciable.

## 2. Actores del negocio

| Actor | Rol |
| --- | --- |
| **Operador ERP** | Carga el Excel de devoluciones que llega desde el sistema ERP externo. |
| **Supervisor** | Realiza la validación física usando la aplicación móvil: inicia/finaliza la grabación, recorre el vehículo y revisa/ajusta el consolidado. |
| **Administrador** | Consulta estadísticas, videos y auditorías, y administra usuarios y permisos. |

## 3. Responsabilidades

### 3.1 Operador ERP
- Exportar la devolución desde el ERP como archivo Excel.
- Cargar el Excel en Angel Vision para la creación de la devolución.

### 3.2 Supervisor
- Seleccionar la devolución a validar.
- Iniciar y finalizar la validación y la grabación de video.
- Recorrer el vehículo guiado por la IA en tiempo real.
- Revisar el consolidado generado y ajustar cantidades si es necesario.
- Tomar la **decisión final** sobre el resultado de la validación.

### 3.3 Administrador
- Consultar estadísticas de validaciones, videos de evidencia y auditorías.
- Administrar usuarios, roles y permisos.

## 4. Contextos delimitados (Bounded Context)

Los contextos delimitados se derivan del modelo entidad-relación existente (`angel_vision.drawio.html`), agrupando sus tablas en contextos de dominio coherentes. Son una lectura de modelado DDD sobre el ER actual; **no alteran el modelo de datos**.

### 4.1 Identidad y Acceso
Gestión de usuarios, roles, permisos y auditoría de acciones del sistema.

| Entidad | Propósito |
| --- | --- |
| `usuario` | Cuentas de los actores del sistema. |
| `rol` | Roles funcionales (Operador ERP, Supervisor, Administrador). |
| `permisos` | Permisos individuales del sistema. |
| `rol_permiso` | Asociación muchos-a-muchos entre roles y permisos. |
| `evento` | Bitácora de auditoría de acciones de usuarios. |

### 4.2 Catálogos
Información maestra de productos, referencias y unidades de empaque.

| Entidad | Propósito |
| --- | --- |
| `categoria` | Categorías de productos. |
| `producto` | Productos de la empresa. |
| `Referencia` | Combinación única de código, descripción, presentación y empaque (lenguaje ubicuo: **Referencia**). |
| `presentacion` | Presentaciones de empaque (p. ej. 400 ml, 1000 ml). |
| `unidad_medida` | Unidades de medida (pacas, unidades, etc.). |

### 4.3 Logística de Devoluciones
Registro de los vehículos y las devoluciones importadas desde el ERP.

| Entidad | Propósito |
| --- | --- |
| `vehiculo` | Vehículo (identificado por placa) del que proviene la devolución. |
| `devolucion` | Devolución de mercancía proveniente del ERP (lenguaje ubicuo: **Devolución**). |
| `detalle_devolucion` | Líneas de la devolución: referencia esperada y cantidad de pacas. |

### 4.4 Validación de Devoluciones
Proceso de validación física ejecutado por el supervisor, con sus sesiones, evidencia en video y consolidados.

| Entidad | Propósito |
| --- | --- |
| `validacion` | Proceso de validación de una devolución (lenguaje ubicuo: **Validación**). |
| `sesion_validacion` | Sesión de validación con fechas de inicio y fin (lenguaje ubicuo: **Sesión de Validación**). |
| `video` | Video oficial de evidencia de la sesión. |
| `consolidado` | Consolidado de la validación (temporal o final). |
| `detalle_consolidado` | Líneas del consolidado con cantidades esperadas. |
| `historial_correcion` | Correcciones del supervisor sobre cantidades del consolidado. |
| `zona_conteo` | Zonas del recorrido usadas por la memoria espacial de la IA. |

### 4.5 Inteligencia Artificial
Resultados de análisis de IA, entrenamiento de modelos y productos detectados.

| Entidad | Propósito |
| --- | --- |
| `resultado_ia` | Resultado global del análisis de IA de una sesión (lenguaje ubicuo: **Resultado IA**). |
| `producto_detectado` | Referencias detectadas por la IA en la sesión. |
| `producto_no_registrado` | Productos encontrados que no estaban en la devolución. |
| `modelo_ia` | Modelos de visión (versión y fecha de entrenamiento). |
| `entrenamiento` | Entrenamientos ejecutados sobre un modelo. |
| `imagen_entrenamiento` | Imágenes etiquetadas usadas en el entrenamiento. |

## 5. Agregados

Los agregados se proponen como lectura DDD del ER existente. Cada agregado tiene una **raíz** que garantiza sus invariantes y entidades hijas.

| Agregado | Raíz | Entidades hijas | Invariante principal |
| --- | --- | --- | --- |
| **Devolución** | `devolucion` | `detalle_devolucion` | La devolución pertenece a un vehículo y proviene del ERP. |
| **Validación** | `validacion` | `sesion_validacion`, `video`, `consolidado`, `detalle_consolidado`, `historial_correcion`, `zona_conteo` | Solo un supervisor valida una devolución a la vez; un único video oficial. |
| **ResultadoIA** | `resultado_ia` | `producto_detectado`, `producto_no_registrado` | La IA solo sugiere; el supervisor confirma antes de impactar el consolidado. |
| **Usuario** | `usuario` | `rol`, `permisos`, `rol_permiso`, `evento` | Un usuario tiene roles con permisos; toda acción queda auditada. |

## 6. Entidades

Las 26 entidades del dominio provienen íntegramente del modelo entidad-relación existente.

| # | Entidad | Claves/atributos principales | Relaciones |
| --- | --- | --- | --- |
| 1 | `usuario` | `id_usuario` (PK), apellidos, `password_hash`, `id_rol` (FK) | N:1 `rol` |
| 2 | `rol` | `id_rol` (PK), nombre, descripcion | 1:N `usuario`, N:M `permisos` |
| 3 | `permisos` | `id_permiso` (PK), nombre, descripcion | N:M `rol` |
| 4 | `rol_permiso` | `rol_permiso` (PK), `id_rol` (FK), `id_permiso` (FK) | N:1 `rol`, N:1 `permisos` |
| 5 | `categoria` | `id_categoria` (PK), nombre, descripcion | 1:N `producto` |
| 6 | `producto` | `id_producto` (PK), nombre, descripcion, `id_categoria` (FK) | 1:N `Referencia`, N:1 `categoria` |
| 7 | `Referencia` | `id_referencia` (PK), codigo, descripcion, `id_producto` (FK) | N:1 `producto`, 1:N `detalle_devolucion`, `producto_detectado`, `detalle_consolidado` |
| 8 | `presentacion` | `id_presentacion` (PK), nombre, descripcion, estado | Catálogo |
| 9 | `unidad_medida` | `id_unidad` (PK), nombre, abreviatura, estado | Catálogo |
| 10 | `vehiculo` | `id_vehiculo` (PK), placa, estado | 1:N `devolucion` |
| 11 | `devolucion` | `id_devolucion` (PK), consecutivo, fecha, `id_vehiculo` (FK) | N:1 `vehiculo`, 1:N `detalle_devolucion`, `validacion` |
| 12 | `detalle_devolucion` | `id_detalle` (PK), `id_devolucion` (FK), `id_referencia` (FK), cantidad_pacas | N:1 `devolucion`, N:1 `Referencia` |
| 13 | `validacion` | `id_validacion` (PK), `id_devolucion` (FK), `id_supervisor` (FK), estado | N:1 `devolucion`, N:1 `usuario`, 1:N `sesion_validacion`, `consolidado` |
| 14 | `sesion_validacion` | `id_sesion` (PK), `id_validacion` (FK), fecha_inicio, fecha_fin | N:1 `validacion`, 1:N `video`, `resultado_ia`, `zona_conteo` |
| 15 | `video` | `id_video` (PK), `id_sesion` (FK), ruta, duracion | N:1 `sesion_validacion` |
| 16 | `resultado_ia` | `id_resultado` (PK), `id_sesion` (FK), confianza_general | N:1 `sesion_validacion`, 1:N `producto_detectado`, `producto_no_registrado` |
| 17 | `producto_detectado` | `id_detectado` (PK), `id_resultado` (FK), `id_referencia` (FK), observacion | N:1 `resultado_ia`, N:1 `Referencia` |
| 18 | `consolidado` | `id_consolidado` (PK), `id_validacion` (FK), fecha, estado | N:1 `validacion`, 1:N `detalle_consolidado` |
| 19 | `detalle_consolidado` | `id_detalle_consolidado` (PK), `id_consolidado` (FK), `id_referencia` (FK), esperado_pacas | N:1 `consolidado`, N:1 `Referencia`, 1:N `historial_correcion` |
| 20 | `producto_no_registrado` | `id_producto_no_registrado` (PK), `id_resultado` (FK), nombre_detectado, imagen | N:1 `resultado_ia` |
| 21 | `zona_conteo` | `id_zona` (PK), `id_sesion` (FK), numero_zona, estado | N:1 `sesion_validacion` |
| 22 | `historial_correcion` | `id_historial` (PK), `id_detalle_consolidado` (FK), cantidad_original, cantidad_modificada | N:1 `detalle_consolidado` |
| 23 | `evento` | `id_evento` (PK), `id_usuario` (FK), accion, descripcion | N:1 `usuario` |
| 24 | `modelo_ia` | `id_modelo` (PK), nombre, version, fecha_entrenamiento | 1:N `entrenamiento` |
| 25 | `entrenamiento` | `id_entrenamiento` (PK), `id_modelo` (FK), fecha, cantidad_imagenes | N:1 `modelo_ia`, 1:N `imagen_entrenamiento` |
| 26 | `imagen_entrenamiento` | `id_imagene` (PK), `id_entrenamiento` (FK), ruta, etiqueta | N:1 `entrenamiento` |

## 7. Objetos Valor

Objetos valor del dominio: atributos sin identidad propia, definidos por su valor e inmutables.

| Objeto valor | Descripción | Ejemplo |
| --- | --- | --- |
| **Placa** | Identificador del vehículo. | `ABC-123` |
| **Consecutivo de devolución** | Número correlativo de la devolución. | `DEV-2026-000123` |
| **Cantidad de pacas** | Cantidad de pacas esperadas/detectadas en una línea. | `12` |
| **Unidades** | Unidades individuales dentro de una paca abierta. | `6` |
| **Código de referencia** | Código único de la referencia. | `REF-4500` |
| **Estado de validación** | Estado del ciclo de vida de la validación. | `Pendiente`, `En validación`, `Procesando`, `Finalizada`, `Sincronizada` |
| **Nivel de confianza** | Confianza de una estimación de la IA. | `0.92` |
| **Ruta de evidencia** | Ubicación del video/imagen de evidencia. | `s3://angel-vision/returns/...` |
| **Presentación** | Presentación de empaque (p. ej. 400 ml vs 1000 ml). | `400 ml` |

## 8. Eventos de dominio

Eventos relevantes del ciclo de vida del negocio (candidatos a publicarse en el bus de eventos de la plataforma).

| Evento | Origen | Descripción |
| --- | --- | --- |
| `DevolucionImportada` | Sistema | Se importó el Excel y se creó la devolución. |
| `DevolucionAsignada` | Sistema | Se seleccionó la devolución a validar. |
| `ValidacionIniciada` | Supervisor | Se inició la validación de la devolución. |
| `SesionIniciada` | Supervisor | Se inició la grabación / sesión de validación. |
| `SesionFinalizada` | Supervisor | Terminó la grabación. |
| `VideoGuardado` | Sistema | Se conservó el video como evidencia. |
| `ConsolidadoGenerado` | IA/Sistema | La IA generó el consolidado temporal al finalizar el recorrido. |
| `CorreccionRegistrada` | Supervisor | El supervisor ajustó cantidades del consolidado. |
| `ValidacionFinalizada` | Supervisor | La validación quedó finalizada con la decisión humana. |
| `ValidacionSincronizada` | Sistema | El dispositivo offline sincronizó los datos con el servidor. |

## 9. Reglas de negocio

1. **Una devolución pertenece a un vehículo** identificado por su placa.
2. La devolución **proviene exclusivamente del ERP** mediante la importación del Excel.
3. **El Excel es temporal**: una vez importado, el sistema no depende de él.
4. **Solo un supervisor valida una devolución a la vez.**
5. **El supervisor tiene la última decisión** sobre el consolidado.
6. **La IA nunca decide**: solo sugiere y genera evidencia; no modifica los datos finales de la devolución.
7. El sistema **funciona sin conexión (offline-first)** y sincroniza cuando vuelve el Internet.
8. **El video se conserva como evidencia** de toda validación.
9. **Solo existe un video oficial** por sesión de validación: durante la sesión el supervisor puede realizar **múltiples intentos temporales de grabación** (archivos locales/temporales reemplazables), pero al finalizar solo el intento seleccionado se conserva como video oficial; los intentos no seleccionados nunca se convierten en videos oficiales.
10. **Toda validación debe quedar registrada** y **toda modificación auditada**.
11. Los productos no esperados **pueden agregarse al consolidado**, con confirmación del supervisor.
12. **La memoria espacial de la IA existe solo durante la validación en curso** y se elimina al finalizar; el conocimiento permanente proviene del catálogo de referencias y del entrenamiento.
13. **Las estimaciones de la IA son controladas**: llevan nivel de confianza y explicación, nunca se presentan como cantidades confirmadas y si la confianza es insuficiente la IA solicita una mejor vista.
14. **Pacas vs unidades**: si el plástico está modificado, contiene menos unidades de las esperadas o unidades de diferentes referencias, la IA analiza los productos individualmente y **no asume una paca**.
15. **La sincronización no sobrescribe la decisión final del supervisor**; los datos locales de la IA jamás reemplazan un consolidado aprobado.

## 10. Casos especiales

- **Producto no esperado**: la IA detecta un producto que no está en la devolución. El sistema lo marca en naranja, permite agregarlo al consolidado y **requiere confirmación del supervisor**. La IA **nunca lo agrega automáticamente** al consolidado.
- **Referencia desconocida**: la IA no logra clasificar la referencia. Genera alerta de "posible referencia desconocida" para revisión manual; el supervisor puede registrarla posteriormente o decidir su inclusión en el consolidado.
- **Paca abierta**: la IA detecta una paca abierta y cuenta las unidades visibles, marcando el resultado para confirmación si la confianza es baja.
- **Paca modificada o mixta**: si el plástico o envoltura está modificado, contiene menos unidades de las esperadas o unidades de diferentes referencias, la IA **analiza los productos individualmente**, identifica las referencias presentes y **no los cuenta como una sola paca**.
- **Estimaciones controladas**: la IA puede estimar cantidades ocultas en pilas homogéneas (p. ej. una cuadrícula 3×3 con capas consistentes) **solo si** hay evidencia visual suficiente y reglas que la respalden. Toda estimación lleva **nivel de confianza** y **solicita confirmación** cuando la confianza es insuficiente. **Nunca presenta una estimación como un hecho confirmado.**
- **Sin conexión**: el supervisor continúa la validación offline; el sistema guarda localmente (Hive/almacenamiento local) la sesión, resultados temporales, detecciones, conteos, eventos y los intentos de video, y **sincroniza** al recuperar Internet sin sobrescribir la decisión final del supervisor.
- **Faltantes**: la IA detecta una posible falta de producto esperado y alerta al supervisor.

## 11. Flujo completo del negocio

```mermaid
flowchart LR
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
    L --> M[Oficina: revisión y sincronización]
```

1. El ERP exporta el Excel con la devolución.
2. El operador importa el Excel en Angel Vision → se crea la **devolución**.
3. El **supervisor** selecciona la devolución e inicia la **validación**.
4. Se inicia la grabación: la cámara graba y la **IA analiza en tiempo real**.
5. La IA detecta referencias, diferencia presentaciones, pacas y unidades, mantiene memoria espacial y **guía al supervisor** durante el recorrido.
6. El supervisor recorre el vehículo guiado por la IA; durante el recorrido puede **detener y repetir la grabación** (los intentos previos quedan como archivos temporales reemplazables).
7. Al finalizar la grabación, el sistema **conserva como video oficial** únicamente el intento seleccionado por el supervisor y lo guarda como evidencia.
8. La IA genera el **consolidado** (temporal) comparando lo esperado con lo detectado.
9. El supervisor **revisa y modifica** el consolidado si es necesario (con correcciones auditadas).
10. El supervisor **finaliza** la validación (decisión final humana).
11. Los datos **sincronizan** cuando hay conexión y quedan disponibles para administración y auditoría.

## 12. Máquina de estados

```mermaid
stateDiagram-v2
    [*] --> Pendiente: Excel importado (DevolucionImportada)
    Pendiente --> EnValidacion: Supervisor selecciona (ValidacionIniciada)
    EnValidacion --> Procesando: Inicia grabación (SesionIniciada)
    Procesando --> Procesando: IA detecta/guía en tiempo real
    Procesando --> Finalizada: Finaliza grabación y consolidado (ValidacionFinalizada)
    Finalizada --> Sincronizada: Sincronización con servidor
    Sincronizada --> [*]
```

| Desde | Hasta | Disparador |
| --- | --- | --- |
| `Pendiente` | `En validación` | Supervisor selecciona la devolución y se registra la validación. |
| `En validación` | `Procesando` | Se inicia la grabación; la IA procesa en tiempo real. |
| `Procesando` | `Finalizada` | Se finaliza la grabación y el supervisor confirma el consolidado. |
| `Finalizada` | `Sincronizada` | El dispositivo sincroniza los datos con el servidor. |

> Nota: durante `Procesando` la IA solo sugiere; la salida a `Finalizada` siempre requiere la decisión del supervisor.

## 13. Responsabilidades de la IA

La IA **trabaja mientras la cámara está grabando**, analiza en tiempo real y **solo sugiere**:

- **Detectar referencias** de mercancía.
- **Diferenciar presentaciones** (p. ej. 400 ml vs 1000 ml).
- **Diferenciar pacas y unidades**, y distinguir **paca cerrada, unidad individual, paca abierta y plástico/envoltura modificada**.
- **Detectar pacas abiertas** y contar unidades.
- **Detectar productos no esperados** (naranja) y **referencias desconocidas**, sin agregarlos automáticamente al consolidado.
- **Mantener memoria espacial temporal** del recorrido para no contar dos veces el mismo producto (la memoria espacial existe solo durante la validación en curso y se elimina al finalizar; el conocimiento permanente proviene del catálogo de referencias y del entrenamiento).
- **Guiar al supervisor** en tiempo real con instrucciones (mensajes y colores).
- **Comparar** lo detectado contra la devolución y **generar el consolidado temporal** (sugerencia) al terminar la grabación, separado del consolidado final aprobado por el supervisor.
- Realizar **inferencia controlada**: estimaciones solo con evidencia visual suficiente, con nivel de confianza y explicación; si la confianza es insuficiente solicita una mejor vista y nunca presenta una estimación como cantidad confirmada.

**Límite irrenunciable:** la IA **nunca modifica la devolución** ni los datos finales; únicamente genera evidencia y recomendaciones.

### Retroalimentación visual de la IA

| Color | Significado |
| --- | --- |
| **Verde** | Producto esperado confirmado. |
| **Amarillo** | Baja confianza, revisar. |
| **Naranja** | Producto encontrado que no está en la devolución. |
| **Rojo** | Producto ya contado. |
| **Azul** | Zona pendiente de inspección. |

### Mensajes de guía

- "Acércate al producto."
- "Enfoca mejor."
- "Mueve la cámara a la derecha."
- "Zona pendiente por revisar."
- "Posible referencia desconocida."
- "Posible faltante detectado."

## 14. Responsabilidades del Supervisor

- Seleccionar la devolución a validar.
- Iniciar y finalizar la validación y la grabación.
- **Decidir repetir la grabación** cuando lo considere necesario (los intentos anteriores no se convierten en video oficial).
- Recorrer el vehículo guiado por la IA.
- Revisar el consolidado generado por la IA.
- Ajustar cantidades y agregar/quitar líneas (con correcciones auditadas).
- **Tomar la decisión final** sobre la validación.

La IA **nunca reemplaza al supervisor**: la decisión final es **siempre humana**.

## 15. Responsabilidades del Sistema

- **Importar el Excel** del ERP y crear la devolución.
- Conservar el **video oficial como evidencia** de cada validación; mantener los **intentos temporales de grabación solo mientras la sesión está activa** (archivos locales/temporales).
- **Registrar toda validación** y **auditar toda modificación**.
- **Generar el consolidado** y mantener la trazabilidad (lo esperado vs lo detectado), conservando el **resultado temporal de IA** y el **consolidado final aprobado** con su historial de corrección.
- Soportar **operación offline** y **sincronizar** cuando haya conexión, sin sobrescribir la decisión final del supervisor.
- Gestionar **usuarios, roles y permisos**.
- Proveer **estadísticas, videos y auditorías** al administrador.

## 16. Diagrama Mermaid del dominio

### 16.1 Diagrama entidad-relación (del ER existente)

```mermaid
erDiagram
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
    entrenamiento ||--o{ imagen_entrenamiento : "usa"
```

### 16.2 Diagrama de contextos delimitados

```mermaid
flowchart TB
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
    ID -->|audita| VAL
```

### 16.3 Diagrama de agregados

```mermaid
flowchart TB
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
    end
```

## 17. Recomendaciones futuras

- **Reconocimiento de referencias nuevas**: ampliar el catálogo de referencias mediante el entrenamiento supervisado de los modelos de IA.
- **Mejora continua**: reentrenamiento supervisado de modelos (`modelo_ia`, `entrenamiento`, `imagen_entrenamiento`) con los resultados confirmados por el supervisor como datos de retroalimentación.
- **Detección de daños**: extender la IA para identificar mercancía dañada durante la validación.
- **Optimización del recorrido**: sugerir la ruta óptima de inspección del vehículo según la memoria espacial.
- **Aumento progresivo de precisión**: consolidar métricas de confianza (`confianza_general`) para medir y elevar la precisión de la IA.
- **Integración formal con el ERP**: evolucionar de la importación por Excel a una integración API nativa.
- **Analítica avanzada**: explotar las estadísticas, videos y auditorías para detectar patrones de devoluciones y mejora de procesos.
