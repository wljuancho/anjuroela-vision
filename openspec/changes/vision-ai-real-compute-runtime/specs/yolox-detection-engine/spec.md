## Purpose

Defines the behavior of a real object-detection engine that runs YOLOX-Nano through an ONNX compute runtime adapter behind the existing `IDetectionEngine` contract, enabling genuine inference while keeping business layers decoupled from the model and from the runtime library.

## ADDED Requirements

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
The engine SHALL map inference results to the `DetectionOutput` contract. Mapping includes a decoder step (1x3549x85 raw tensor to `DetectedObject` bounding boxes) that is currently **PENDING**: the engine MUST NOT improvise an unverified decoder, and MUST NOT claim validated detection precision.

#### Scenario: Decoder still pending
- **WHEN** `detect` completes a real inference but the decoder is not implemented yet
- **THEN** the engine MUST return a `DetectionOutput` with an empty detected-object list, mark the decode state as pending in output metadata, and reflect the real model version

#### Scenario: Decoder implemented
- **WHEN** the decoder is implemented and inference succeeds
- **THEN** the engine MUST convert raw predictions into `DetectedObject` entries (class id/name, confidence, bounding box) and honor the input confidence threshold, class filter, and max detections

#### Scenario: No validated precision claim
- **WHEN** the engine reports detection results
- **THEN** it MUST NOT claim that detection accuracy/precision has been validated against ground truth

### Requirement: Supported classes
The engine SHALL report the class names it can associate with inferred class ids.

#### Scenario: Class list availability
- **WHEN** `get_supported_classes` is called after a model is loaded
- **THEN** the engine MUST return the model label list (or an empty list while decoding is pending)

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