# Domain Patterns

Factories, policies, specifications, and domain events for the vision domain.

## Structure

```
app/core/domain/patterns/
├── __init__.py
├── events.py          # Domain event dataclasses
├── repositories.py    # Repository protocols
├── factories.py       # Factory protocols
├── policies.py        # Policy protocols
└── specifications.py  # Specification protocols
```

## Domain Events

Events are frozen dataclasses satisfying the `DomainEvent` protocol:

| Event | Trigger | Payload |
|-------|---------|---------|
| `DetectionCreatedEvent` | New detection created | detection_id, frame_id, label |
| `DetectionReviewedEvent` | Detection marked reviewed | detection_id, frame_id, label |
| `TrackingObjectCreatedEvent` | New tracking object | tracking_object_id, session_id, external_id |
| `TrackingObjectLostEvent` | Object marked lost | tracking_object_id, session_id, last_frame_id |
| `SessionCreatedEvent` | New session created | session_id, source_url |
| `SessionStartedEvent` | Session starts processing | session_id |
| `SessionCompletedEvent` | Session completes | session_id |
| `SessionFailedEvent` | Session fails | session_id, error_message |

## Repositories

Protocols extending `Repository[T]` from `app/core/interfaces.py`:

| Repository | Extra Methods |
|-----------|--------------|
| `FrameRepository` | find_by_session_id, find_by_sequence_range |
| `DetectionRepository` | find_by_frame_id, find_by_session_id, find_by_label |
| `TrackingObjectRepository` | find_by_session_id, find_active_by_session, find_by_external_id |
| `SessionRepository` | find_by_status, find_recent |

## Factories

Protocols for entity construction:

| Factory | Creates | Key Parameters |
|---------|---------|---------------|
| `FrameFactory` | Frame | session_id, sequence, data_ref, resolution |
| `DetectionFactory` | Detection | frame_id, label, confidence, bounding_box |
| `SessionFactory` | Session | video_metadata, config |

## Policies

Protocols for business rule evaluation:

| Policy | Methods | Purpose |
|--------|---------|---------|
| `DetectionPolicy` | is_satisfied(detection) | Filter/validate detections |
| `TrackingPolicy` | should_merge, should_create_new, should_mark_lost | Tracking behavior rules |

## Specifications

Composable predicate protocols:

```python
from app.core.domain.patterns.specifications import DetectionSpecification

class HighConfidenceDetection:
    def is_satisfied_by(self, detection: Detection) -> bool:
        return detection.confidence >= 0.8

class VehicleDetection:
    def is_satisfied_by(self, detection: Detection) -> bool:
        return detection.label in ("car", "truck", "bus")

# Compose with & (AND), | (OR), ~ (NOT)
high_confidence_vehicles = HighConfidenceDetection() & VehicleDetection()
non_vehicle = ~VehicleDetection()
```
