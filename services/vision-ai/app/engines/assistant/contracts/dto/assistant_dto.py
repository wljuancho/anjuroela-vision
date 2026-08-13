"""Assistant engine DTOs.

Data transfer objects for assistant engine inputs and outputs.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ....shared.dto import EngineInput, EngineOutput


@dataclass(frozen=True)
class AssistantInput(EngineInput):
    """Input data for assistant operations.
    
    Attributes:
        query: Natural language query text
        conversation_id: Optional conversation identifier
        query_type: Type of query (question, command, analysis)
        context: Additional context for the query
        language: Language code (e.g., 'en', 'es')
        include_vision_context: Whether to include vision context
    """
    
    query: str = ""
    conversation_id: Optional[str] = None
    query_type: str = "question"
    context: Dict[str, Any] = field(default_factory=dict)
    language: str = "en"
    include_vision_context: bool = True


@dataclass(frozen=True)
class AssistantOutput(EngineOutput):
    """Output data from assistant operations.
    
    Attributes:
        response: Generated response text
        confidence: Confidence in the response (0.0 to 1.0)
        query_type: Detected query type
        entities: Extracted entities from the query
        suggestions: Suggested follow-up questions
        sources: Sources used to generate the response
    """
    
    response: str = ""
    confidence: float = 0.0
    query_type: str = "question"
    entities: List[Dict[str, Any]] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    sources: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class ConversationMessage:
    """Represents a message in a conversation.
    
    Attributes:
        id: Unique identifier for this message
        role: Role of the message sender (user, assistant)
        content: Message content
        timestamp: Message timestamp
        metadata: Additional metadata
    """
    
    id: UUID = field(default_factory=uuid4)
    role: str = "user"
    content: str = ""
    timestamp: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class AssistantConfig:
    """Configuration for assistant engine.
    
    Attributes:
        max_response_length: Maximum response length
        default_language: Default language code
        context_window: Number of messages to keep in context
        confidence_threshold: Minimum confidence for responses
        enable_suggestions: Whether to generate suggestions
    """
    
    max_response_length: int = 1000
    default_language: str = "en"
    context_window: int = 10
    confidence_threshold: float = 0.5
    enable_suggestions: bool = True
