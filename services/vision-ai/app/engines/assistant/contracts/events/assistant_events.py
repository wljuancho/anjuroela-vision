"""Assistant engine events.

Events published by the assistant engine to notify about
query processing and conversation management.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID

from ....shared.events import EngineEvent, ProcessingStarted, ProcessingCompleted


@dataclass(frozen=True)
class QueryReceived(ProcessingStarted):
    """Event published when a query is received.
    
    Attributes:
        query: The query text
        query_type: Type of query
        conversation_id: Optional conversation identifier
    """
    
    query: str = ""
    query_type: str = "question"
    conversation_id: Optional[str] = None


@dataclass(frozen=True)
class ResponseGenerated(ProcessingCompleted):
    """Event published when a response is generated.
    
    Attributes:
        response: The generated response
        confidence: Confidence in the response
        query_type: Detected query type
        num_entities: Number of extracted entities
    """
    
    response: str = ""
    confidence: float = 0.0
    query_type: str = "question"
    num_entities: int = 0


@dataclass(frozen=True)
class ConversationStarted(EngineEvent):
    """Event published when a conversation starts.
    
    Attributes:
        conversation_id: The conversation identifier
        context: Initial context
    """
    
    conversation_id: str = ""
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ConversationEnded(EngineEvent):
    """Event published when a conversation ends.
    
    Attributes:
        conversation_id: The conversation identifier
        message_count: Number of messages in the conversation
        duration_seconds: Conversation duration in seconds
    """
    
    conversation_id: str = ""
    message_count: int = 0
    duration_seconds: float = 0.0


@dataclass(frozen=True)
class AssistantFailed(EngineEvent):
    """Event published when assistant processing fails.
    
    Attributes:
        query: The query that failed
        conversation_id: Optional conversation identifier
        error_code: Error code identifier
        error_message: Human-readable error message
        recoverable: Whether the error is recoverable
    """
    
    query: str = ""
    conversation_id: Optional[str] = None
    error_code: str = ""
    error_message: str = ""
    recoverable: bool = False
