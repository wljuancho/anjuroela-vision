## Purpose

Provides decoupled in-process messaging for engines and infrastructure through an event bus for publish/subscribe domain events and a command bus for dispatchable operations.

## ADDED Requirements

### Requirement: Event bus
The system SHALL provide an in-process event bus supporting publish/subscribe of domain events.

#### Scenario: Publish event
- **WHEN** a component publishes an event
- **THEN** the bus MUST deliver the event to all subscribed handlers for its event type

#### Scenario: Subscribe handler
- **WHEN** a component subscribes to an event type
- **THEN** the handler MUST receive all subsequently published events of that type

#### Scenario: Handler isolation
- **WHEN** a subscriber handler raises an error while processing an event
- **THEN** the bus MUST NOT prevent other subscribers from receiving that event

#### Scenario: Unsubscribe handler
- **WHEN** a handler unsubscribes from an event type
- **THEN** the handler MUST no longer receive events of that type

#### Scenario: No subscriber
- **WHEN** an event is published and no handler is subscribed to its type
- **THEN** the publish MUST complete successfully without error

### Requirement: Command bus
The system SHALL provide a command bus for dispatching commands to registered handlers.

#### Scenario: Dispatch command
- **WHEN** a command is dispatched
- **THEN** the bus MUST route it to the registered handler for that command type and return its result

#### Scenario: No handler
- **WHEN** a command is dispatched with no registered handler
- **THEN** the bus MUST raise a typed not-found error

#### Scenario: Handler failure
- **WHEN** a command handler fails
- **THEN** the bus MUST propagate the failure to the dispatcher with the command context

#### Scenario: Command registration
- **WHEN** a handler registers for a command type
- **THEN** the bus MUST associate it and route subsequent dispatches to it

### Requirement: Messaging reliability
The system SHALL record messaging activity for observability without coupling the buses to engines.

#### Scenario: Event record
- **WHEN** an event is published or a command is dispatched
- **THEN** the bus MUST make a record of the message type, identifier, and timestamp available to observability consumers

#### Scenario: Engine decoupling
- **WHEN** engines communicate through the buses
- **THEN** publishers and subscribers MUST reference only event/command types and not each other's implementations
