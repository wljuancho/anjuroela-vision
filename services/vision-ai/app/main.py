from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.api.dependencies import get_analyze_video_use_case
from app.api.dependency_provider import ContainerDependencyProvider
from app.application.dto import AnalyzeVideoRequest
from app.application.use_cases.interfaces import AnalyzeVideoUseCase
from app.runtime.composition import build_composition_root


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Build the composition root and run the runtime lifecycle at startup.

    The root and its dependency provider are exposed through ``app.state``
    so FastAPI dependencies (see ``app.api.dependencies``) can resolve the
    runtime services. The lifecycle coordinator starts the registered
    engines (currently the headless detection engine) at startup.
    """
    root = build_composition_root()
    app.state.composition_root = root
    app.state.dependency_provider = ContainerDependencyProvider(root.container)
    await root.lifecycle.start()
    try:
        yield
    finally:
        await root.lifecycle.stop()


app = FastAPI(
    title="Angel Vision AI Service",
    description="Microservicio de Procesamiento de Vision Artificial e IA",
    version="1.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "healthy", "service": "vision-ai"}

@app.post("/analyze")
def analyze_video(
    payload: AnalyzeVideoRequest,
    use_case: AnalyzeVideoUseCase = Depends(get_analyze_video_use_case),
) -> dict:
    result = use_case.execute(payload)
    if result.is_error():
        raise HTTPException(status_code=422, detail=result.error.to_dict())

    session = result.value
    metadata = session.video_metadata or {}
    return {
        "status": session.status.value,
        "session_id": session.id,
        "video_url": metadata.get("video_url"),
        "pipeline": metadata.get("pipeline_name"),
        "correlation_id": metadata.get("correlation_id"),
        "total_detections": metadata.get("total_detections", 0),
        "duration_ms": metadata.get("duration_ms"),
    }
