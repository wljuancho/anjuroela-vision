## 1. PropÃ³sito, alcance y fundamentos

- [x] 1.1 Redactar la portada y la secciÃ³n "PropÃ³sito y alcance" del documento con actores (Operador ERP, Supervisor, Administrador), rol de la IA (solo sugiere) y relaciÃ³n con el ERP.
- [x] 1.2 Redactar las secciones de fundamentos: arquitectura de integraciÃ³n, RESTful, NestJS/OpenAPI 3/Swagger, base URL y convenciones de nombres.
- [x] 1.3 Redactar versionado de la API, cÃ³digos HTTP usados, contrato de error estÃ¡ndar y convenciones transversales (identificadores, fechas, paginaciÃ³n, filtros, ordenamiento).

## 2. Seguridad: autenticaciÃ³n y autorizaciÃ³n

- [x] 2.1 DiseÃ±ar el mÃ³dulo de AutenticaciÃ³n (login, refresh, logout, cambio de contraseÃ±a) con JWT y refresh rotativo.
- [x] 2.2 DiseÃ±ar la autorizaciÃ³n por roles (Operador ERP, Supervisor, Administrador) con la matriz de permisos por mÃ³dulo.

## 3. CatÃ¡logos y maestros

- [x] 3.1 DiseÃ±ar los endpoints del mÃ³dulo de Usuarios (CRUD, roles, estado, activaciÃ³n/desactivaciÃ³n).
- [x] 3.2 DiseÃ±ar los endpoints de CatÃ¡logos (categorÃ­a, producto, referencia, presentaciÃ³n, unidad de medida) y VehÃ­culos.

## 4. Devoluciones e importaciÃ³n de Excel

- [x] 4.1 DiseÃ±ar los endpoints del mÃ³dulo de Devoluciones (listado, consulta, detalles, asignaciÃ³n de supervisor).
- [x] 4.2 DiseÃ±ar la subida de Excel del ERP (multipart, procesamiento asÃ­ncrono, consulta de estado y errores de filas).

## 5. ValidaciÃ³n y visiÃ³n IA

- [x] 5.1 DiseÃ±ar los endpoints del ciclo de validaciÃ³n (inicio/fin de sesiÃ³n, video oficial, estado de la validaciÃ³n).
- [x] 5.2 DiseÃ±ar los endpoints de resultados IA (detecciones, comparaciÃ³n factura, productos no registrados) y del consolidado con correcciones y confirmaciÃ³n del supervisor.

## 6. SincronizaciÃ³n offline y tiempo real

- [x] 6.1 DiseÃ±ar los endpoints de sincronizaciÃ³n offline (pull incremental, push con cola, tombstones, conflictos con confirmaciÃ³n del supervisor).
- [x] 6.2 DiseÃ±ar el streaming de cÃ¡mara (WebSocket), los canales WebSocket y los eventos SSE (progreso IA, importaciÃ³n, sincronizaciÃ³n, auditorÃ­a).

## 7. Reportes, auditorÃ­a y cierre

- [x] 7.1 DiseÃ±ar los endpoints de Reportes y Dashboard (agregaciones para el Administrador).
- [x] 7.2 DiseÃ±ar los endpoints de AuditorÃ­a (eventos de dominio e historial de correcciones) y ConfiguraciÃ³n.
- [x] 7.3 Redactar la secciÃ³n "Estructura completa de la API" organizada por mÃ³dulos y los diagramas Mermaid (integraciÃ³n, autenticaciÃ³n, sincronizaciÃ³n, validaciÃ³n con cÃ¡mara).

## 8. Entregables

- [x] 8.1 Generar `documentacion/API_REST_Angel_Vision_v1.0.md` completo y verificar que no se modificÃ³ ningÃºn archivo existente.
- [x] 8.2 Crear el script auxiliar en `scratch/` y generar `documentacion/API_REST_Angel_Vision_v1.0.docx` equivalente.
