# Hoja de Ruta de Desarrollo (Roadmap) - Angel Vision

Este documento detalla la planificación por fases sugerida para el desarrollo del proyecto Angel Vision, desde la fase inicial de infraestructura hasta el despliegue en producción.

```mermaid
gantt
    title Plan de Desarrollo Angel Vision
    dateFormat  YYYY-MM-DD
    section Fase 1
    Infraestructura y Base: 2026-07-17, 7d
    section Fase 2
    Módulos del Backend y DB: 2026-07-24, 14d
    section Fase 3
    Clientes Web y Móvil: 2026-08-07, 21d
    section Fase 4
    Integración Pipelines IA: 2026-08-28, 14d
    section Fase 5
    Auditoría y Producción: 2026-09-11, 7d
```

---

## Fase 1: Arquitectura e Infraestructura Inicial (Completado)
- [x] Configuración de directrices de código global (`.editorconfig`, `.prettierrc`, `.eslintrc.json`, `.gitignore`).
- [x] Contenedores Docker para bases de datos (PostgreSQL, Redis) y almacenamiento de objetos (MinIO).
- [x] Configuración de Proxy Nginx para enrutamiento seguro local.
- [x] Scaffolding de módulos del Backend (NestJS), estructura de vistas de Frontend (React), Flutter móvil y microservicio AI (FastAPI).

## Fase 2: Implementación de Base de Datos y APIs Backend
- [ ] Definición del esquema Prisma (`prisma/schema.prisma`) para todas las entidades (User, Product, Invoice, Return, AuditLog).
- [ ] Implementación del módulo de autenticación avanzada (`Auth`) utilizando JWT, Refresh Token y Argon2id.
- [ ] Construcción de controladores, servicios y repositorios CRUD para `Users`, `Products`, `Invoices`, e `Integration API`.
- [ ] Configuración del sistema de colas asíncronas con Redis y BullMQ para procesar videos en segundo plano.
- [ ] Habilitación de Rate Limiting y seguridad Helmet en el middleware NestJS.

## Fase 3: Desarrollo de Interfaces de Clientes (Web y Móvil)
- [ ] **Frontend Web**:
  - Implementación de páginas de autenticación, panel de control administrativo y listado de devoluciones.
  - Vistas de auditoría y reportes analíticos con TanStack Query y Shadcn UI.
- [ ] **Frontend Móvil (Flutter)**:
  - Pantallas de autenticación y lista de devoluciones asignadas.
  - Implementación del módulo de cámara nativo (`camera`) para grabación y subida directa de videos a MinIO.
  - Lectura local de códigos de barra (ZXing).

## Fase 4: Integración del Pipeline de IA
- [ ] Programación del pipeline en FastAPI:
  - Cargar pesos YOLOv8 para detección de mercancía y empaque.
  - Rastreo continuo de productos utilizando ByteTrack.
  - Reconocimiento de etiquetas/textos utilizando PaddleOCR.
  - Re-identificación visual (FastReID) para verificar concordancia con facturas.
- [ ] Consumo del endpoint FastAPI por el backend NestJS tras finalizar la subida de video de devoluciones.
- [ ] Visualización de bounding boxes y logs de IA en el cliente móvil y panel web.

## Fase 5: Pruebas, Auditoría y Preparación de Producción
- [ ] Pruebas unitarias y de integración end-to-end (NestJS/PyTest).
- [ ] Hardening de Nginx con SSL/TLS en producción.
- [ ] Pruebas de carga del pipeline de video en FastAPI.
- [ ] Configuración del almacenamiento escalable en AWS S3 o MinIO en la nube.
