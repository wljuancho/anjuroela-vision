## Why

Angel Vision requires a modular AI engine architecture where each computer vision capability (detection, tracking, classification, etc.) is isolated, testable, and replaceable. Without formal contracts and interfaces, engines become tightly coupled, making it impossible to swap implementations, test in isolation, or scale independently.

## What Changes

- Create 11 independent AI engine modules with strict interface boundaries
- Define contracts, DTOs, events, and exceptions for each engine
- Establish base classes and shared patterns for engine lifecycle management
- Implement repository patterns for engine configuration and state persistence
- Create controller interfaces for engine orchestration
- No model implementations, no algorithms, no OpenCV/YOLO usage

## Capabilities

### New Capabilities

- `detection-engine`: Object detection contract, interfaces, DTOs, events, exceptions
- `tracking-engine`: Object tracking across frames contract and interfaces
- `spatial-memory-engine`: Spatial awareness and memory persistence contracts
- `classification-engine`: Image/video classification contract and interfaces
- `counting-engine`: Object counting and statistics contract and interfaces
- `inference-engine`: Model inference orchestration contract and interfaces
- `comparison-engine`: Visual comparison and diff contract and interfaces
- `assistant-engine`: AI assistant interaction contract and interfaces
- `learning-engine`: Online learning and adaptation contract and interfaces
- `training-engine`: Model training orchestration contract and interfaces
- `quality-engine`: Quality assessment and scoring contract and interfaces

### Modified Capabilities

_(none - this is a greenfield infrastructure change)_

## Impact

- **Code**: New modules under `apps/vision-ai/services/` or equivalent engine directory structure
- **Dependencies**: Shared kernel interfaces only; no external ML/CV libraries required
- **Architecture**: Establishes foundational contracts that all future engine implementations must follow
- **Testing**: Enables mock-based testing of all engine interactions
