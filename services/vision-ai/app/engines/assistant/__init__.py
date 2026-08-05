"""Assistant engine module.

This module provides interfaces, entities, services, and controllers
for natural language query processing and conversation management.
"""

from .contracts import (
    IAssistantEngine,
    AssistantInput,
    AssistantOutput,
    AssistantConfig,
    QueryReceived,
    ResponseGenerated,
    ConversationStarted,
    ConversationEnded,
    AssistantFailed,
    AssistantException,
    AssistantInputException,
    AssistantProcessingException,
    AssistantConfigException,
    AssistantTimeoutException,
    ConversationNotFoundException,
    QueryNotSupportedException,
)
from .entities import AssistantResponse, Conversation, QueryEntity
from .repositories import IAssistantRepository
from .services import AssistantService
from .controllers import IAssistantController

__all__ = [
    # Interfaces
    "IAssistantEngine",
    "IAssistantRepository",
    "IAssistantController",
    # DTOs
    "AssistantInput",
    "AssistantOutput",
    "AssistantConfig",
    # Events
    "QueryReceived",
    "ResponseGenerated",
    "ConversationStarted",
    "ConversationEnded",
    "AssistantFailed",
    # Exceptions
    "AssistantException",
    "AssistantInputException",
    "AssistantProcessingException",
    "AssistantConfigException",
    "AssistantTimeoutException",
    "ConversationNotFoundException",
    "QueryNotSupportedException",
    # Entities
    "AssistantResponse",
    "Conversation",
    "QueryEntity",
    # Services
    "AssistantService",
]
