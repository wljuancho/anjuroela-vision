"""Assistant engine entities.

Domain entities for assistant operations.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4


@dataclass
class AssistantResponse:
    """Represents an assistant response.
    
    Attributes:
        id: Unique identifier for this response
        conversation_id: The conversation this response belongs to
        query: The original query
        response: The generated response
        confidence: Confidence in the response (0.0 to 1.0)
        query_type: Detected query type
        entities: Extracted entities from the query
        sources: Sources used to generate the response
        created_at: Timestamp when the response was generated
    """
    
    id: UUID = field(default_factory=uuid4)
    conversation_id: str = ""
    query: str = ""
    response: str = ""
    confidence: float = 0.0
    query_type: str = "question"
    entities: List[Dict[str, Any]] = field(default_factory=list)
    sources: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Conversation:
    """Represents a conversation session.
    
    Attributes:
        id: Unique identifier for this conversation
        name: Human-readable conversation name
        messages: List of messages in the conversation
        context: Context data for the conversation
        created_at: Timestamp when the conversation was created
        updated_at: Timestamp when the conversation was last updated
        ended_at: Timestamp when the conversation ended
    """
    
    id: str = ""
    name: str = ""
    messages: List[Dict[str, Any]] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = None


@dataclass
class QueryEntity:
    """Represents an extracted entity from a query.
    
    Attributes:
        id: Unique identifier for this entity
        name: Entity name
        type: Entity type (person, location, object, etc.)
        value: Entity value
        confidence: Confidence in the extraction
        start_pos: Start position in the query
        end_pos: End position in the query
    """
    
    id: UUID = field(default_factory=uuid4)
    name: str = ""
    type: str = "unknown"
    value: Any = None
    confidence: float = 0.0
    start_pos: int = 0
    end_pos: int = 0
