## Purpose

Defines the behavior of a real object-detection engine that runs YOLOX-Nano through an ONNX compute runtime adapter behind the existing `IDetectionEngine` contract, enabling genuine inference while keeping business layers decoupled from the model and from the runtime library.

## Requirements

### Requirement: Real detection engine behind the existing contract
The system SHALL provide a detection engine that satisfies the existing `IDetectionEngine` contract and runs a real ONNX inference when selected by configuration.

#### Scenario: Engine selection
- **WHEN** configuration enables the real ONNX runtime
- **THEN** the CompositionRoot MUST wire the real engine behind `IDetectionEngine` and the `/analyze` pipeline MUST consume it without pipeline changes

#### Scenario: Identity
- **WHEN** the engine reports its identifier and type
- **THEN** it MUST report a stable engine id and the `detection` engine type

### Requirement: Model loading at startup
The engine SHALL load YOLOX-Nano through the compute runtime port during initialization.

#### Scenario: Loadable model path
- **WHEN** the configured model path is valid and the compute runtime can load it
- **THEN** the engine MUST load the model and become ready with it

#### Scenario: Unloadable model path
- **WHEN** the configured model path is missing, invalid, or the runtime fails to load it
- **THEN** the engine MUST report a typed model-not-found error and the service MUST keep the headless engine available as fallback

### Requirement: Real inference
The engine SHALL execute real inference on the loaded model for each detection request.

#### Scenario: Detection with raw frame payload
- **WHEN** `detect` is called with a `DetectionInput` that includes an optional raw frame payload
- **THEN** the engine MUST preprocess the payload into the model input tensor, run inference through the compute runtime, and return a `DetectionOutput`

#### Scenario: Detection without frame payload
- **WHEN** `detect` is called with a `DetectionInput` that has no frame payload
- **THEN** the engine MUST raise a typed detection input exception, since real inference requires pixel data

### Requirement: Contract mapping with documented pending decoder
The engine SHALL map inference results to the `DetectionOutput` contract by decoding the confirmed YOLOX raw tensor (`1x3549x85`) into `DetectedObject` entries (class id, class name, confidence, bounding box). Decoding MUST follow the actual export semantics of the model artifact in use (grid/stride offsets and log width/height for boxes, sigmoid objectness and class scores), MUST compute final confidence as objectness times the class score, and MUST NOT claim validated detection precision without a real evaluation dataset.

#### Scenario: Decoded detections
- **WHEN** `detect` completes a real inference on a valid frame
- **THEN** the engine MUST return `DetectedObject` entries decoded from the raw output whose box coordinates, confidence, and class reflect the model predictions, honoring the input confidence threshold, class filter, and max detections, and the output metadata MUST mark the decode state as decoded

#### Scenario: No surviving detections
- **WHEN** all decoded candidates fall below the confidence threshold or are removed by non-maximum suppression
- **THEN** the engine MUST return an empty detected-object list with success and the decode state still marked as decoded

#### Scenario: Unsupported raw layout
- **WHEN** the raw tensor layout is incompatible with the expected decode format (unexpected per-candidate length or class count)
- **THEN** the engine MUST raise a typed detection processing error instead of returning misleading results

#### Scenario: No validated precision claim
- **WHEN** the engine reports detection results
- **THEN** it MUST NOT claim that detection accuracy/precision has been validated against ground truth

### Requirement: Supported classes
The engine SHALL report the class names it can associate with inferred class ids from the model's class set (80 COCO labels).

#### Scenario: Class list availability
- **WHEN** `get_supported_classes` is called after a model is loaded
- **THEN** the engine MUST return the model label list, class ids MUST map to those labels, and no class MAY be attached to a business reference

### Requirement: Threshold handling
The engine SHALL honor confidence threshold configuration and the `DetectionInput` threshold.

#### Scenario: Invalid threshold
- **WHEN** a caller sets a confidence threshold outside the valid range (0.0-1.0)
- **THEN** the engine MUST raise a typed detection input exception

#### Scenario: Effective threshold
- **WHEN** `detect` is called
- **THEN** the engine MUST apply the threshold from the input when provided, otherwise the configured default

### Requirement: Headless fallback
The system SHALL keep the headless detection engine as the default runtime and as a fallback when the real engine is disabled or fails to start, without breaking the analyze pipeline.

#### Scenario: Default runtime is headless
- **WHEN** configuration does not enable the real ONNX runtime
- **THEN** the service MUST register the headless engine behind `IDetectionEngine` and `/analyze` MUST continue returning empty detections as it does today

#### Scenario: Real engine startup failure
- **WHEN** the real engine is enabled but fails to load its model
- **THEN** the service MUST fall back to the headless engine and MUST NOT crash or change the analyze response contract

### Requirement: GPU never assumed
The engine SHALL default to CPU execution and SHALL NOT assume or require a GPU.

#### Scenario: CPU by default
- **WHEN** the real engine is enabled without an explicit GPU provider
- **THEN** it MUST run on the CPU provider

#### Scenario: GPU requested but unavailable
- **WHEN** a GPU provider is requested but not available
- **THEN** the engine MUST NOT run on GPU and MUST report the actual provider in use without faking GPU usage

### Requirement: Decoder component isolation
The system SHALL decode YOLOX raw inference output in a dedicated component that takes the raw tensor and returns technology-neutral detections; decoding SHALL NOT be embedded in the pipeline, composition root, controllers, use cases, or business rules.

#### Scenario: Isolated decode
- **WHEN** the raw output is passed to the decoder
- **THEN** it MUST produce detections deterministically without side effects or coupling to the pipeline or business layer

#### Scenario: Technology-neutral classes
- **WHEN** a detection carries a class
- **THEN** it MUST expose class id and class name as model-native detection information and MUST NOT claim a specific business reference

### Requirement: YOLOX bounding box decoding
The decoder SHALL transform YOLOX grid/stride predictions into bounding boxes in the model input space and map them to the original frame coordinate system. Output boxes MUST be valid: no NaN/Inf values, no negative coordinates, corners ordered (x1 <= x2, y1 <= y2), and clipped to the frame bounds.

#### Scenario: Grid decode
- **WHEN** a candidate is decoded
- **THEN** its center x/y and width/height MUST be computed from the grid cell, stride, and network offsets, mapped into the model input space, and the letterbox transform MUST be applied to produce coordinates in the original frame space

#### Scenario: Frame-size awareness
- **WHEN** the frame dimensions differ from the model input size
- **THEN** boxes MUST be mapped using the actual frame size and the letterbox geometry, never by assuming a fixed resolution

#### Scenario: Valid coordinates
- **WHEN** decoding produces a non-finite, negative, inverted, or out-of-bounds coordinate
- **THEN** the decoder MUST clamp or ignore it so detections never carry NaN, Inf, inverted corners, or out-of-image boxes

### Requirement: Confidence scoring
The system SHALL compute final detection confidence as the product of objectness and the class score, and SHALL apply the confidence threshold from configuration instead of a hard-coded value.

#### Scenario: Confidence composition
- **WHEN** a candidate is scored
- **THEN** its confidence MUST equal objectness times the class score

#### Scenario: Configurable threshold
- **WHEN** the confidence threshold is configured
- **THEN** candidates MUST be kept or dropped according to that configured value

### Requirement: Class-aware non-maximum suppression
The system SHALL filter overlapping detections with non-maximum suppression using an IoU threshold from configuration; suppression SHALL be class-aware (applied only among detections of the same class) and deterministic.

#### Scenario: Duplicate removal
- **WHEN** two same-class boxes overlap above the NMS IoU threshold
- **THEN** the lower-confidence detection MUST be suppressed

#### Scenario: Keep distinct objects
- **WHEN** overlapping boxes above the IoU threshold represent different classes
- **THEN** the class-aware NMS MUST keep both detections

#### Scenario: Configurable IoU threshold
- **WHEN** the NMS threshold is configured
- **THEN** suppression SHALL follow the configured value instead of a hard-coded default