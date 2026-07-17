# Guía de Instalación y Ejecución - Angel Vision

Este documento contiene las instrucciones para desplegar el entorno de desarrollo y la lista de dependencias requeridas.

## Levantar Entorno de Desarrollo (Docker)

La forma más rápida de levantar toda la infraestructura y servicios del proyecto es utilizando Docker Compose:

1. Copia el archivo de entorno de ejemplo:
   ```bash
   cp .env.example .env
   ```
2. Ejecuta Docker Compose:
   ```bash
   docker-compose --env-file .env -f docker-compose.yml -f docker-compose.dev.yml up --build
   ```

Esto levantará los siguientes servicios:
- **Nginx Reverse Proxy**: Puerto `80` / `443`
- **React Frontend**: Servido mediante Nginx en `http://localhost/` (Puerto de desarrollo `5173`)
- **NestJS API Backend**: Accesible en `http://localhost/api/docs` (Swagger)
- **FastAPI Vision AI**: Accesible en `http://localhost/ai/docs`
- **PostgreSQL**: Puerto `5432`
- **Redis**: Puerto `6379`
- **MinIO**: Puerto `9000` (API de almacenamiento) y `9001` (Consola de control web)

---

## Ejecución Local y Desarrollo (Sin Docker para Apps)

Si deseas correr de forma local los servicios sin Docker:

### 1. Backend (NestJS)
```bash
cd apps/backend
npm install
npx prisma db push
npm run start:dev
```

### 2. Frontend Web (React)
```bash
cd apps/web
npm install
npm run dev
```

### 3. Mobile App (Flutter)
```bash
cd apps/mobile
flutter pub get
flutter run
```

### 4. Vision AI (Python FastAPI)
```bash
cd services/vision-ai
python -m venv venv
# En Windows:
venv\Scripts\activate
# En Linux/macOS:
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

---

## DEPENDENCIAS QUE DEBE INSTALAR EL DESARROLLADOR

A continuación se detallan las herramientas globales y dependencias externas que requieren una instalación manual o específica en la estación de trabajo del desarrollador:

### 1. Flutter SDK
- **Versión Recomendada**: `>= 3.10.x`
- **Propósito**: Framework de desarrollo multiplataforma para compilar la aplicación móvil.
- **Instalación**: Sigue los pasos oficiales en [Flutter Docs](https://docs.flutter.dev/get-started/install).

### 2. Android Studio & Android SDK
- **Versión Recomendada**: Android Studio Giraffe o superior.
- **Propósito**: Emuladores, herramientas de construcción Gradle y Android SDK para compilar la app móvil.
- **Instalación**: Descargar desde [Android Studio](https://developer.android.com/studio) y configurar las variables de entorno `ANDROID_HOME`.

### 3. Node.js LTS
- **Versión Recomendada**: `v18.x` o `v20.x`
- **Propósito**: Entorno de ejecución para React y NestJS.
- **Instalación**: Utilizar [nvm](https://github.com/nvm-sh/nvm) o descargar directamente de [Node.js](https://nodejs.org/).

### 4. Python
- **Versión Recomendada**: `3.10.x` (Evitar 3.11+ inicialmente debido a compatibilidad de versiones de PyTorch/PaddleOCR).
- **Propósito**: Ejecutar el microservicio de Inteligencia Artificial y entrenamiento local.
- **Instalación**: Descargar desde [Python.org](https://www.python.org/downloads/). Asegúrate de marcar "Add Python to PATH" durante la instalación en Windows.

### 5. CUDA Toolkit (Opcional para GPU)
- **Versión Recomendada**: `CUDA 11.8` o `12.1` con cuDNN compatible.
- **Propósito**: Acelerar por hardware la inferencia y entrenamiento de YOLO, PyTorch y FastReID.
- **Instalación**: Descargar del centro de descargas oficiales de [NVIDIA CUDA](https://developer.nvidia.com/cuda-downloads).

### 6. Git & Docker Desktop
- **Propósito**: Control de versiones y ejecución de contenedores.
- **Instalación**: Instalar [Docker Desktop](https://www.docker.com/products/docker-desktop/) habilitando integración con WSL2 en Windows.

### 7. Librerías Externas de Vision AI (Instalación en Código)
Las siguientes librerías de IA y Visión requieren dependencias de sistema adicionales o descarga de pesos:
- **YOLOv8 Weights**: Descargar pesos preentrenados `yolov8n.pt` o `yolov8s.pt` desde Ultralytics y colocarlos en la carpeta `services/vision-ai/weights/`.
- **ORB-SLAM3**: Requiere compilación manual de C++ y dependencias como Pangolin, OpenCV y Eigen3 si se ejecuta fuera de contenedores optimizados.
- **FastReID / PaddleOCR**: Requieren compiladores de C++ (como Build Tools de Visual Studio en Windows) y CMake para compilar algunas extensiones nativas durante la instalación de pip.
- **FFmpeg**: Necesario para el procesamiento y re-encodificación de grabaciones de video de devoluciones. Descargar e incorporar al PATH del sistema de desarrollo.
