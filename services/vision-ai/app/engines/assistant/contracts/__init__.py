"""Assistant engine contracts.

This package contains all contract definitions for the assistant engine.
"""

from .interfaces.assistant_engine import IAssistantEngine
from .dto.assistant_dto import AssistantInput, AssistantOutput, AssistantConfig
from .events.assistant_events import (
    QueryReceived,
    ResponseGenerated,
    ConversationStarted,
    ConversationEnded,
    AssistantFailed,
)
from .exceptions.assistant_exceptions import (
    AssistantException,
    AssistantInputException,
    AssistantProcessingException,
    AssistantConfigException,
    AssistantTimeoutException,
    ConversationNotFoundException,
    QueryNotSupportedException,
)

__all__ = [
    "IAssistantEngine",
    "AssistantInput",
    "AssistantOutput",
    "AssistantConfig",
    "QueryReceived",
    "ResponseGenerated",
    "ConversationStarted",
    "ConversationEnded",
    "AssistantFailed",
    "AssistantException",
    "AssistantInputException",
    "AssistantProcessingException",
    "AssistantConfigException",
    "AssistantTimeoutException",
    "ConversationNotFoundException",
    "QueryNotSupportedException",
]
