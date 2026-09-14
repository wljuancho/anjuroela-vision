## Purpose

Defines the behavior of a real ONNX Runtime compute adapter that satisfies the existing `ComputeRuntimePort` contract, giving the service an in-process inference backend for ONNX models without coupling business layers to the runtime library.

## ADDED Requirements

### Requirement: ONNX Runtime compute adapter
The system SHALL provide a compute adapter implementing the existing `ComputeRuntimePort` contract using ONNX Runtime.

#### Scenario: Load a model
- **WHEN** a consumer requests a model load with a valid model path
- **THEN** the adapter MUST create an inference session for that path and return a model handle usable for inference

#### Scenario: Run inference
- **WHEN** a consumer calls inference with a model handle and a preprocessed input tensor
- **THEN** the adapter MUST execute the session and return the raw model output

#### Scenario: Release a model
- **WHEN** a consumer releases a model handle
- **THEN** the adapter MUST free the associated session and resources

### Requirement: Session reuse
The adapter SHALL reuse one inference session per loaded model instead of recreating it for every inference call.

#### Scenario: Consecutive inference calls
- **WHEN** a consumer runs two or more inference calls for the same loaded model
- **THEN** the adapter MUST execute all of them on the same session instance

### Requirement: Provider selection and validation
The adapter SHALL accept a requested execution provider list and validate it against the providers actually available in the runtime.

#### Scenario: Requested provider available
- **WHEN** a consumer requests an execution provider that is available
- **THEN** the adapter MUST configure the session with that provider

#### Scenario: Requested provider unavailable
- **WHEN** a consumer requests an execution provider that is not available
- **THEN** the adapter MUST report the unavailable provider as a typed error and MUST NOT silently claim it is in use

#### Scenario: Default provider
- **WHEN** a consumer does not specify providers
- **THEN** the adapter MUST default to `CPUExecutionProvider`

### Requirement: Capability reporting
The adapter SHALL report its device type, available device, and supported precision based on the providers and device actually in use.

#### Scenario: CPU inference
- **WHEN** the adapter runs on the CPU provider
- **THEN** it MUST report a CPU device type and MUST NOT report a GPU device or precision

#### Scenario: No GPU claim
- **WHEN** a GPU provider is requested but not available
- **THEN** the adapter MUST never report a GPU device, even if GPU was requested

### Requirement: Model load validation
The adapter SHALL validate a model before loading: the file MUST exist, MUST be an `.onnx` file, and its declared input/output shapes MUST match the shapes the consumer expects (configurable).

#### Scenario: Missing model file
- **WHEN** a consumer requests a model whose path does not exist
- **THEN** the adapter MUST raise a typed error that identifies the missing path

#### Scenario: Wrong file extension
- **WHEN** a consumer requests a model file that is not an `.onnx` file
- **THEN** the adapter MUST reject the load with a typed error

#### Scenario: Shape mismatch
- **WHEN** the loaded model declares input/output shapes that differ from the expected shapes
- **THEN** the adapter MUST reject the load with a typed error identifying the mismatch

### Requirement: Typed error reporting
The adapter SHALL raise typed errors for runtime failures instead of leaking raw library exceptions to consumers.

#### Scenario: Inference failure
- **WHEN** an inference call fails at runtime
- **THEN** the adapter MUST raise a typed error while leaving the session available for subsequent calls

#### Scenario: Invalid handle
- **WHEN** a consumer calls inference or release with an unknown model handle
- **THEN** the adapter MUST raise a typed error

### Requirement: Raw output responsibility
The adapter SHALL return the raw model output and SHALL NOT apply model-specific postprocessing (decode, NMS, class mapping).

#### Scenario: Decoder outside the adapter
- **WHEN** a consumer receives inference output
- **THEN** the output MUST be the raw tensor result, and any decoding MUST be left to the consumer