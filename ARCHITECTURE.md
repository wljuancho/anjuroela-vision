# Arquitectura del Proyecto - Angel Vision

Este documento detalla los principios de diseño de software y la arquitectura del sistema Angel Vision.

## Resumen Arquitectónico

Angel Vision utiliza un enfoque híbrido:
1. **Backend Principal**: Monolito Modular (Modular Monolith) que simplifica el despliegue y la administración de datos, asegurando una separación modular clara.
2. **Servicio de IA**: Microservicio independiente especializado en computación intensiva de visión computacional, desacoplado del flujo de negocio.

```mermaid
graph TD
    Web[Apps: React Web] -->|HTTP / WS| Proxy[Nginx Gateway]
    Mobile[Apps: Flutter Mobile] -->|HTTP| Proxy
    Proxy -->|/api| Backend[Apps: NestJS Backend]
    Proxy -->|/ai| VisionAI[Services: FastAPI Vision AI]
    Proxy -->|/storage| MinIO[(MinIO S3)]
    
    Backend -->|Prisma ORM| DB[(PostgreSQL)]
    Backend -->|Queue / Cache| Cache[(Redis)]
    Backend -->|Trigger Jobs| VisionAI
    VisionAI -->|Read Video| MinIO
```

---

## Principios y Diseños Implementados

### 1. Clean Architecture (Arquitectura Limpia)
Tanto en el backend (NestJS) como en el frontend (React y Flutter), se implementa una separación estricta en capas:
- **Capa de Dominio (Domain / Core)**: Contiene las entidades de negocio puras, reglas de negocio e interfaces. No depende de ningún framework ni librería externa.
- **Capa de Aplicación (Use Cases / Services)**: Implementa la lógica de negocio del caso de uso. Orquesta el flujo de datos desde y hacia las entidades.
- **Capa de Infraestructura (Adapters / Repositories)**: Detalla la persistencia (Prisma/Hive), llamadas HTTP externas (Axios/Dio), drivers de cámara, etc.
- **Capa de Presentación (Controllers / UI)**: Controladores API (NestJS REST/Swagger) y componentes visuales (React/Flutter).

### 2. Domain-Driven Design (DDD)
- Se modela la lógica del dominio mediante **Entidades**, **Value Objects**, y **Agregados**.
- **Contextos Delimitados (Bounded Contexts)**: Cada módulo de NestJS representa un contexto de dominio bien delimitado (e.g. `Returns`, `Audit`, `Auth`).

### 3. SOLID
- **Single Responsibility (SRP)**: Cada clase tiene una única razón para cambiar. Los controladores manejan peticiones, los casos de uso ejecutan lógica y los repositorios manipulan la base de datos.
- **Open/Closed (OCP)**: Los casos de uso están abiertos a extensión mediante inyección de dependencias pero cerrados a modificación directa.
- **Liskov Substitution (LSP)**: Las interfaces del repositorio garantizan que el mecanismo de almacenamiento pueda ser reemplazado (e.g. cambiar SQL Server por PostgreSQL sin romper la lógica).
- **Interface Segregation (ISP)**: Interfaces pequeñas y específicas para cada caso de uso y repositorio.
- **Dependency Inversion (DIP)**: Los módulos de alto nivel (Use Cases) no dependen de módulos de bajo nivel (DB Drivers), ambos dependen de abstracciones (Interfaces).

### 4. Modular Monolith
En NestJS, cada módulo (`Auth`, `Users`, `Products`, `Invoices`, `Returns`, `Reports`, `Vision`, `Audit`, `Notifications`, `Settings`) encapsula sus propios controladores, servicios, repositorios y usecases. Las dependencias entre módulos se inyectan a través de interfaces bien definidas, facilitando una futura migración a microservicios si la escala lo requiere.
