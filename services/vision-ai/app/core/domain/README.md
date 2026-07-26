# Domain Entities

Vision-AI domain entities and value objects — the ubiquitous language of the service.

## Structure

```
app/core/domain/
├── __init__.py
├── entities/
│   ├── __init__.py
│   ├── value_objects.py   # PixelFormat, Resolution, Timestamp, ConfidenceScore, Coordinates
│   ├── bounding_box.py    # BoundingBox
│   ├── frame.py           # Frame
│   ├── detection.py       # Detection
│   ├── tracking_object.py # TrackingObject
│   ├── inference_result.py # InferenceResult
│   ├── video_metadata.py  # VideoMetadata
│   └── session.py         # Session
└── patterns/
    ├── __init__.py
    ├── events.py          # Domain events
    ├── repositories.py    # Repository interfaces
    ├── factories.py       # Factory interfaces
    ├── policies.py        # Policy interfaces
    └── specifications.py  # Specification interfaces
```

## Entities

| Entity | Base Class | Identity | Description |
|--------|-----------|----------|-------------|
| `Frame` | `BaseEntity` | UUID | Single video frame within a session |
| `Detection` | `AggregateRoot` | UUID | Object detection result from inference |
| `TrackingObject` | — | UUID + external_id | Persistent identity across frames |
| `Session` | — | UUID | Top-level analysis session aggregate |

## Value Objects

| Value Object | Attributes | Description |
|-------------|-----------|-------------|
| `PixelFormat` | RGB, BGR, RGBA, GRAYSCALE | Pixel format enum |
| `Resolution` | width, height | Frame/video resolution |
| `Timestamp` | seconds, frame_number | Temporal position |
| `ConfidenceScore` | value (0.0–1.0) | Detection confidence |
| `Coordinates` | x, y | 2D point |
| `BoundingBox` | x_min, y_min, x_max, y_max | Normalized bounding box |
| `InferenceResult` | model_name, detection_ids, timing | Model output metadata |
| `VideoMetadata` | source_url, duration, fps, codec | Video source properties |

## Relationships

```
Session ──owns──▶ VideoMetadata
Session ──produces──▶ [Detection, TrackingObject]
Frame ──belongs_to──▶ Session
Detection ──belongs_to──▶ Frame
Detection ──has──▶ BoundingBox
TrackingObject ──accumulates──▶ [TrajectoryPoint]
```

## Usage

```python
from app.core.domain.entities.session import Session, SessionStatus
from app.core.domain.entities.video_metadata import VideoMetadata

# Create a session
video = VideoMetadata(source_url="http://...", duration_seconds=120.0, fps=30.0)
session = Session(video_metadata=video)

# Transition lifecycle
session.start()   # PENDING → PROCESSING
session.complete() # PROCESSING → COMPLETED
```
