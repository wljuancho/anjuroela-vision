## Context

The "Angel Vision" project is a multi-technology platform consisting of React (Web UI), Flutter (Mobile App), NestJS (central business Backend), and FastAPI (AI Vision service). To enable smooth collaboration, code quality, containerized development, and a clean path to production, a standardized workspace layout, configuration set, and infrastructure scaffolding must be designed and created.

## Goals / Non-Goals

**Goals:**
- Design and bootstrap a complete, professional, modular workspace structure.
- Generate docker-compose configurations (`docker-compose.yml`, `docker-compose.dev.yml`, `docker-compose.prod.yml`) that boot React, NestJS, FastAPI, PostgreSQL, Redis, MinIO, and Nginx.
- Configure code styling, linting, and git tracking (.editorconfig, .prettierrc, .eslintrc.js, .gitignore, .env.example).
- Detail dependencies and outline developer installation instructions.
- Author the core architecture documentation (ARCHITECTURE.md, PROJECT_STRUCTURE.md, INSTALL.md, ROADMAP.md) explaining structural choices.

**Non-Goals:**
- Writing actual business logic (e.g., authentication controller code, camera scanning, YOLO pipeline run methods).
- Building user interface pages or screens.
- Training models or installing dependencies on the local host automatically if they require manual setup.

## Decisions

### 1. Monorepo vs Multi-repo structure
- **Decision:** A consolidated single repository (monorepo-style but without complex monorepo tooling initially to minimize overhead) is chosen. All source code is housed under an `apps/` and `services/` namespace.
- **Rationale:** Keeps all project artifacts together, simplifying development using Docker Compose and coordinate changes across backend, web, mobile, and AI.

### 2. NestJS Architecture Style
- **Decision:** Modular Monolith with Clean Architecture and Domain-Driven Design (DDD) principles.
- **Rationale:** A monolithic approach is easy to deploy and develop, while modular structure ensures features (Auth, Users, Products, etc.) are strictly isolated. DDD/Clean Architecture guarantees that logic is decoupled from frameworks, databases, and network controllers.

### 3. Nginx Reverse Proxy
- **Decision:** Use Nginx in development as a unified gateway container.
- **Rationale:** Prevents CORS issues by presenting a single domain origin to the client web application and mobile app. Routes requests to NestJS (`/api`), FastAPI (`/ai`), MinIO console/storage (`/storage`), and React Web UI (`/`).

## Risks / Trade-offs

- **Risk:** Multi-language environment (TypeScript, Dart, Python) can cause dependency mismatches or build bloat.
  - **Mitigation:** Rely on Docker containers for development. Each service is fully isolated. Host machine configuration is minimized to standard requirements.
- **Risk:** Large Flutter SDK and camera-related permissions on mobile cannot be fully run inside Docker.
  - **Mitigation:** Flutter remains a separate local environment, but its services are mapped to talk to the local docker host network.
