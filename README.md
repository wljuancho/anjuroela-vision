# Anjuroela Vision

Plataforma empresarial de visión artificial para validar devoluciones de mercancía.

## Arquitectura del Proyecto

Este es un monorepositorio que aloja todos los componentes del sistema Angel Vision:
- **`apps/backend`**: Backend central modular monolith construido con NestJS, TypeScript, Prisma, PostgreSQL y Redis (BullMQ).
- **`apps/web`**: Aplicación de administración y panel de control web desarrollada con React, TypeScript, Vite, TailwindCSS y Shadcn UI.
- **`apps/mobile`**: Aplicación móvil para operadores en almacén desarrollada con Flutter, Dart, Riverpod, Hive y Go Router.
- **`services/vision-ai`**: Microservicio de visión artificial y procesamiento de imágenes con Python, FastAPI, OpenCV, PyTorch, YOLO, ByteTrack, FastReID, PaddleOCR y ORB-SLAM3.

Para más detalles sobre la arquitectura y la estructura del proyecto, consulta los documentos de documentación en la raíz:
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)
- [INSTALL.md](INSTALL.md)
- [ROADMAP.md](ROADMAP.md)

## Requisitos Previos

- Docker Desktop / Docker Engine con Docker Compose
- Node.js v18 o superior & npm o pnpm
- Flutter SDK (para desarrollo móvil)
- Python 3.10+ (para desarrollo local de IA)

## Inicio Rápido con Docker

Levanta todos los servicios de infraestructura y desarrollo con un solo comando:

```bash
docker-compose --env-file .env.example -f docker-compose.yml -f docker-compose.dev.yml up --build
```

Esto iniciará:
- **Nginx Proxy**: `http://localhost/` (Redirige a frontend web, backend API en `/api`, FastAPI en `/ai` y MinIO en `/storage`)
- **Web App**: `http://localhost:5173/` (React Dev Server)
- **Backend API**: `http://localhost:3000/api/docs` (NestJS Swagger)
- **AI Service**: `http://localhost:8000/ai/docs` (FastAPI Swagger)
- **PostgreSQL**: `localhost:5432`
- **Redis**: `localhost:6379`
- **MinIO S3 API / Console**: `localhost:9000` / `localhost:9001`
