## Why

Currently, the "Angel Vision" project has no initial scaffolding, directory structure, or configuration files. Setting up a professional development workspace with a modular monolith Backend (NestJS), Frontend (React/Vite/TailwindCSS/Shadcn), Mobile App (Flutter), and a separate AI microservice (Python/FastAPI), along with shared tools and Docker containerization is required as a foundation before business logic is implemented.

## What Changes

This change creates the entire folder structure and all configuration files for Angel Vision, including:
- Development, production, and base Docker Compose files.
- Necessary Dockerfiles for all components.
- Standard developer tools configurations (.editorconfig, .prettierrc, .eslintrc, .gitignore, .env.example).
- Top-level files (README.md, LICENSE).
- Folder layout for backend modules (Auth, Users, Products, Invoices, Returns, Reports, Vision, Audit, Notifications, Settings) following modular Clean Architecture/DDD.
- Folder layout for web components following feature-first and Clean Architecture.
- Flutter mobile app folder structure with core, features, shared, services (camera, auth, returns, scanner, settings, routing).
- Vision AI FastAPI service structure with app, api, core, models, tracking, OCR, slam, reid, pipelines.
- Auto-install logic and initialization where possible (package.json files, requirements.txt, pubspec.yaml, etc.).
- Complete architecture documentation (ARCHITECTURE.md, PROJECT_STRUCTURE.md, INSTALL.md, ROADMAP.md).

## Capabilities

### New Capabilities
- `angel-vision-infra`: Complete professional project architecture, directory structure, docker configurations, development tools, and architecture documentation.

### Modified Capabilities
<!-- No modified capabilities since this is a new project setup -->

## Impact

This is a bootstrapping change. It touches the root workspace directory and scaffolds all sub-projects. It does not introduce any business logic code.
