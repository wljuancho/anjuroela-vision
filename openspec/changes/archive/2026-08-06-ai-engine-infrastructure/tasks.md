## 1. Integration ports

- [x] 1.1 Add `ComputeRuntimePort` protocol to `shared/ports.py` with load/infer/release and capability reporting (device type, available device, supported precision)
- [x] 1.2 Add `VisionPort` protocol to `shared/ports.py` with frame read/convert/resize/draw operations
- [x] 1.3 Add `LoggingPort` protocol to `shared/ports.py` with level/message/structured-fields logging
- [x] 1.4 Add `TelemetryPort` and `MetricsPort` protocols to `shared/ports.py` (tracing spans, metric name/value/labels)
- [x] 1.5 Add `HealthCheckPort` protocol to `shared/ports.py` (component name, status, details)
- [x] 1.6 Verify `StoragePort` and `MessageBrokerPort` cover the storage/messaging needs and add port-level tests asserting no concrete backend imports are required

## 2. Dependency injection container

- [x] 2.1 Create `app/runtime/container.py` with `Container.register(abstraction, factory)` and `Container.resolve(abstraction)` (lazy singleton construction, factory receives the container)
- [x] 2.2 Raise a typed resolution error for missing bindings and a typed error for circular dependencies

## 3. Engine registry

- [x] 3.1 Create `app/runtime/engine_registry.py` with `register(engine_type, engine_id, engine)` and duplicate/unknown-type conflict errors
- [x] 3.2 Implement `resolve(engine_type)` (primary instance) and `resolve_by_id(engine_id)` with a typed not-found error
- [x] 3.3 Validate engine types against the known `IEngine` contract set

## 4. Event bus

- [x] 4.1 Create `app/runtime/event_bus.py` with `subscribe(event_type, handler)` returning an unsubscribe handle and `publish(event)` delivering to all handlers for the type
- [x] 4.2 Isolate handler failures (one failing handler must not prevent others from receiving the event)
- [x] 4.3 Record each published event (type, id, timestamp) for observability consumers

## 5. Command bus

- [x] 5.1 Create `app/runtime/command_bus.py` with `register(command_type, handler)` and `dispatch(command)` returning the handler result
- [x] 5.2 Raise a typed not-found error when a command has no handler and propagate handler failures to the dispatcher
- [x] 5.3 Record each dispatched command (type, id, timestamp) for observability consumers

## 6. Pipeline runtime

- [x] 6.1 Define the `PipelineStep` protocol (name + `async run(ctx)`) and `PipelineContext` in `app/pipelines/context.py` (correlation id, key/value shared state, cancellation)
- [x] 6.2 Create `app/pipelines/builder.py` with `PipelineBuilder` producing an ordered `PipelineDefinition`, rejecting empty and invalid steps
- [x] 6.3 Create `app/pipelines/registry.py` with `PipelineRegistry` (register by name, resolve, duplicate-conflict and not-found errors)
- [x] 6.4 Create `app/pipelines/manager.py` with `PipelineManager.execute(name)` running steps in order on a fresh context, aborting on first failure, and `stop(name)` cancelling the active run
- [x] 6.5 Expose pipeline status (idle/running) from the manager

## 7. Lifecycle coordinator

- [x] 7.1 Create `app/runtime/lifecycle.py` coordinating initialize/start/stop across all registered engines, aggregating per-engine failures
- [x] 7.2 Stop engines in reverse start order and release resources on shutdown

## 8. Wiring and re-exports

- [x] 8.1 Add `app/runtime/__init__.py` and `app/pipelines/__init__.py` re-exporting public infrastructure types
- [x] 8.2 Update `services/vision-ai/ARCHITECTURE.md` documenting the new `app/runtime/`, `app/pipelines/`, and integration port modules

## 9. Tests

- [x] 9.1 Add tests for the DI container (register/resolve, missing binding, circular dependency)
- [x] 9.2 Add tests for the engine registry (register, duplicate, unknown type, resolve by type/id, not-found)
- [x] 9.3 Add tests for the event bus (subscribe/publish, isolation, unsubscribe, no-subscriber publish)
- [x] 9.4 Add tests for the command bus (register/dispatch, no-handler error, handler failure propagation)
- [x] 9.5 Add tests for the pipeline runtime (builder validation, registry, sequential execution, step failure abort, cancellation, status)
- [x] 9.6 Add tests for the lifecycle coordinator (initialize/start/stop ordering, aggregated engine failures)
