from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.dependency_provider import ContainerDependencyProvider
from app.runtime.composition import build_composition_root


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Build the composition root and run the runtime lifecycle at startup.

    The root and its dependency provider are exposed through ``app.state``
    so FastAPI dependencies (see ``app.api.dependencies``) can resolve the
    runtime services. The lifecycle coordinator currently runs over zero
    registered engines; concrete engines will be registered as they are
    implemented.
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
def analyze_return(video_url: str):
    return {
        "status": "processing",
        "video_url": video_url,
        "results": {
            "validation": "pending_ai_pipeline"
        }
    }
