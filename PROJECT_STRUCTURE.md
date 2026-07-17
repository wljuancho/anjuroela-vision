# Estructura del Proyecto - Angel Vision

Este documento explica el propósito y contenido de cada carpeta en el espacio de trabajo.

## Directorio de Nivel Superior

```
angel-vision/
├── apps/                    # Aplicaciones principales del sistema
│   ├── backend/             # Monolito modular con NestJS, Prisma y Postgres
│   ├── web/                 # Dashboard web administrativo en React / Vite
│   └── mobile/              # Aplicación móvil de operador en Flutter
├── services/
│   └── vision-ai/           # Microservicio de procesamiento de imágenes con FastAPI
├── infrastructure/
│   └── nginx/               # Configuración del Gateway Nginx
├── docker/                  # Dockerfiles específicos para cada componente
│   ├── backend/
│   ├── web/
│   └── vision-ai/
├── openspec/                # Contratos y documentación de OpenSpec (cambios y specs)
├── scratch/                 # Scripts auxiliares para el desarrollo
```

---

## 1. Apps

### 1.1 Backend (`apps/backend`)
Estructurado usando Clean Architecture y DDD. Cada módulo contiene:
- `controllers/`: Manejadores de entrada REST y decoración de Swagger.
- `services/`: Lógica de orquestación de NestJS.
- `repositories/`: Capa de abstracción de base de datos (Prisma).
- `entities/`: Representación interna del dominio del negocio.
- `dtos/`: Estructuras de validación de entrada/salida.
- `use-cases/`: Lógica pura de casos de uso empresariales.
- `interfaces/`: Definiciones de contratos.
- `validation/`: Reglas de validación personalizadas.

### 1.2 Web (`apps/web`)
Estructura Feature-First para React:
- `layouts/`: Plantillas de diseño visual (Sidebar, Login, etc.).
- `pages/`: Vistas de página principales asociadas a rutas.
- `features/`: Módulos de lógica auto-contenidos (e.g. `returns`, `users`).
- `shared/`: Componentes comunes, estilos y constantes compartidas.
- `components/`: Componentes atómicos de UI reutilizables (Botones, inputs).
- `hooks/`: Ganchos reactivos compartidos.
- `services/`: Consultas API y llamadas Axios.
- `routes/`: Enrutamiento con React Router.

### 1.3 Mobile (`apps/mobile`)
Organización modular de Flutter:
- `lib/core/`: Utilidades principales, temas y componentes transversales.
- `lib/features/`: Módulos funcionales de la aplicación móvil:
  - `camera/`: Control e interfaz de la cámara y grabaciones.
  - `authentication/`: Login, token refresh y gestión de sesión.
  - `returns/`: Lista de devoluciones pendientes y estados.
  - `scanner/`: Lector de códigos de barras (ZXing/ORB-SLAM3 integration).
  - `settings/`: Configuración del dispositivo y almacenamiento local (Hive).
- `lib/shared/`: Widgets comunes.
- `lib/services/`: Clientes HTTP (Dio), almacenamiento.
- `lib/routing/`: Gestión de navegación de Go Router.

---

## 2. Services

### 2.1 Vision AI (`services/vision-ai`)
Estructura especializada en procesamiento paralelo y pipelines de IA:
- `app/api/`: Rutas endpoints FastAPI.
- `app/core/`: Configuración central del microservicio.
- `app/models/`: Clases de definición y wrappers de modelos (YOLO, PaddleOCR).
- `app/tracking/`: Algoritmos de rastreo (ByteTrack).
- `app/ocr/`: Reconocimiento óptico de caracteres (PaddleOCR / ZXing).
- `app/slam/`: Reconstrucción espacial y geometría (ORB-SLAM3).
- `app/reid/`: Re-identificación de mercancía (FastReID).
- `app/pipelines/`: Pipelines de procesamiento secuencial de video.
- `training/`: Código para reentrenamiento de modelos YOLO.
- `datasets/`: Enlaces y anotaciones para sets de entrenamiento.
- `weights/`: Almacén de archivos de pesos entrenados (`*.pt`, `*.onnx`).
