## MODIFIED Requirements

### Requirement: Detection Input DTO
The system SHALL define a `DetectionInput` DTO containing frame data and configuration, including an optional raw frame payload so real detection engines can receive pixel data while headless/stub engines remain valid.

#### Scenario: DTO construction
- **WHEN** a detection request is initiated
- **THEN** the system MUST accept a `DetectionInput` with frame reference and detection parameters

#### Scenario: Optional raw frame payload
- **WHEN** a real detection engine requires pixel data
- **THEN** the `DetectionInput` MUST accept an optional raw frame payload in addition to the frame reference, and the DTO MUST remain fully valid when the payload is omitted