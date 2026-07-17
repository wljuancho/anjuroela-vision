from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Angel Vision AI Service",
    description="Microservicio de Procesamiento de Vision Artificial e IA",
    version="1.0",
    docs_url="/docs",
    openapi_url="/openapi.json"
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
