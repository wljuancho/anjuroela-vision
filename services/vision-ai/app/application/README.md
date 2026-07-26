# Application Layer

Service interfaces, use cases, and pipeline orchestration for the Vision AI service.

## Structure

```
app/application/
├── __init__.py
├── dto.py                    # AnalyzeVideoRequest, SessionResults, SessionStatusResponse
├── services/
│   ├── __init__.py
│   └── interfaces.py         # VideoIngestionService, DetectionService, TrackingService
├── use_cases/
│   ├── __init__.py
│   └── interfaces.py         # AnalyzeVideoUseCase, GetSessionResultsUseCase, ManageSessionUseCase
└── pipeline/
    ├── __init__.py
    ├── context.py            # PipelineContext
    └── stages.py             # PipelineStage protocol
```

## Architecture

The application layer orchestrates domain logic without containing business rules itself.

```
┌─────────────────────────────────────────────┐
│                  API Layer                   │
│            (app/api/schemas.py)              │
├─────────────────────────────────────────────┤
│              Use Cases                       │
│  AnalyzeVideoUseCase, GetSessionResults...  │
├─────────────────────────────────────────────┤
│            Application Services              │
│  VideoIngestionService, DetectionService... │
├─────────────────────────────────────────────┤
│              Pipeline                         │
│  PipelineContext → PipelineStage → ...       │
├─────────────────────────────────────────────┤
│              Domain Layer                    │
│  Session, Detection, TrackingObject, Frame  │
└─────────────────────────────────────────────┘
```

**Dependency rule:** Use cases depend on services. Services depend on domain entities and repositories. The domain layer has no outward dependencies.

## Application Services

| Service | Responsibility | Returns |
|---------|---------------|---------|
| `VideoIngestionService` | Validate and ingest video sources | `Result[Session, VisionAIError]` |
| `DetectionService` | Run inference on frames | `Result[list[Detection], VisionAIError]` |
| `TrackingService` | Associate detections with tracking objects | `Result[list[TrackingObject], VisionAIError]` |

## Use Cases

| Use Case | Orchestrates |
|----------|-------------|
| `AnalyzeVideoUseCase` | Full pipeline: ingestion → detection → tracking |
| `GetSessionResultsUseCase` | Retrieve results for a session |
| `ManageSessionUseCase` | Start, cancel, get status |

## Pipeline

### PipelineContext

Tracks pipeline execution state: current frame, counters, status, errors.

```python
from app.application.pipeline.context import PipelineContext

ctx = PipelineContext(session_id="123", total_frames=3600)
ctx.record_frame_processed()  # current_frame_number: 1
ctx.record_detections(5)       # detections_count: 5
ctx.progress_percentage        # 0.028%
```

### PipelineStage

Protocol for composable processing steps:

```python
from app.application.pipeline.stages import PipelineStage
from app.application.pipeline.context import PipelineContext
from shared.result import Ok

class DetectionStage:
    @property
    def name(self) -> str:
        return "detection"

    def process(self, context: PipelineContext) -> Result[PipelineContext, VisionAIError]:
        # Run detection on current frame
        context.record_detections(count)
        return Ok(context)
```

## DTOs

| DTO | Direction | Purpose |
|-----|-----------|---------|
| `AnalyzeVideoRequest` | Inbound | Video analysis request |
| `SessionResults` | Outbound | Complete analysis results |
| `SessionStatusResponse` | Outbound | Session status with progress |
| `DetectionDTO` | Outbound | Detection result |
| `TrackingObjectDTO` | Outbound | Tracking object result |
