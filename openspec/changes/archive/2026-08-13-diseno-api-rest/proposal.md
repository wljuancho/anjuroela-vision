## Why

Angel Vision ya cuenta con el dominio del negocio documentado, el catálogo de casos de uso y el modelo Prisma/PostgreSQL. Falta el contrato de integración definitivo: la API REST que consumirán las apps móvil (Flutter) y web (React) y que expondrá el backend NestJS. Sin este diseño canónico, cada equipo definirá endpoints por su cuenta y la sincronización offline, la IA y los módulos no serán consistentes.

## What Changes

- Documento canónico `documentacion/API_REST_Angel_Vision_v1.0.md` que diseña por completo la API REST de Angel Vision, sin implementar código.
- Diseño RESTful compatible con NestJS, OpenAPI 3 y Swagger.
- Autenticación y autorización con JWT y roles (Operador ERP, Supervisor, Administrador).
- Estrategia de sincronización offline (Flutter) con conflictos y cola de operaciones.
- Soporte para subida de Excel, subida de video, streaming de cámara y eventos en tiempo real (WebSockets/SSE).
- Convenciones transversales: versionado, paginación, filtros, ordenamiento, códigos HTTP, errores, validaciones y Swagger tags.
- Entregable DOCX equivalente generado mediante script auxiliar en `scratch/`.
- No modifica ningún archivo existente del repositorio (cambio estrictamente documental).

## Capabilities

### New Capabilities
- `rest-api-design`: Requisitos del documento canónico de diseño de la API REST de Angel Vision (estructura, cobertura de endpoints por módulo, convenciones REST, seguridad JWT/roles, sincronización offline, uploads, streaming, realtime, entregables MD/DOCX).

### Modified Capabilities

## Impact

- Documentación: se crean `documentacion/API_REST_Angel_Vision_v1.0.md` y `.docx`.
- Script auxiliar en `scratch/` para generar el DOCX.
- Sin cambios en código: no se toca `apps/backend`, ni `apps/mobile`, ni `apps/web`, ni el schema Prisma.
- Sirve como contrato de referencia para futuras implementaciones de controladores NestJS y clientes Flutter/React.
