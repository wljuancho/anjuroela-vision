"""Base event classes for AI engines.

All engine events must extend these base classes to enable
event-driven communication between engines.
"""

from abc import ABC
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID, uuid4


@dataclass(frozen=True)
class EngineEvent(ABC):
    """Base class for all engine events.
    
    All engine events must extend this class. Events are immutable
    and carry information about what happened in the engine.
    
    Attributes:
        event_id: Unique identifier for this event
        engine_id: Identifier of the engine that published this event
        timestamp: When the event occurred
        metadata: Additional event metadata
    """
    
    event_id: UUID = field(default_factory=uuid4)
    engine_id: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class EngineStarted(EngineEvent):
    """Event published when an engine starts.
    
    Attributes:
        engine_type: The type of engine that started
        config_summary: Summary of the configuration used
    """
    
    engine_type: str = ""
    config_summary: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class EngineStopped(EngineEvent):
    """Event published when an engine stops.
    
    Attributes:
        engine_type: The type of engine that stopped
        reason: Reason for stopping
    """
    
    engine_type: str = ""
    reason: str = ""


@dataclass(frozen=True)
class EngineError(EngineEvent):
    """Event published when an engine encounters an error.
    
    Attributes:
        error_code: Error code identifier
        error_message: Human-readable error message
        recoverable: Whether the error is recoverable
    """
    
    error_code: str = ""
    error_message: str = ""
    recoverable: bool = False


@dataclass(frozen=True)
class ProcessingStarted(EngineEvent):
    """Event published when an engine starts processing.
    
    Attributes:
        request_id: Identifier of the request being processed
        input_type: Type of input being processed
    """
    
    request_id: UUID = field(default_factory=uuid4)
    input_type: str = ""


@dataclass(frozen=True)
class ProcessingCompleted(EngineEvent):
    """Event published when an engine completes processing.
    
    Attributes:
        request_id: Identifier of the request that completed
        success: Whether processing was successful
        processing_time_ms: Time taken to process in milliseconds
        output_summary: Summary of the output produced
    """
    
    request_id: UUID = field(default_factory=uuid4)
    success: bool = True
    processing_time_ms: float = 0.0
    output_summary: Dict[str, Any] = field(default_factory=dict)
