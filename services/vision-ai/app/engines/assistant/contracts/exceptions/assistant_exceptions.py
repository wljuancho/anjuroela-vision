"""Assistant engine exceptions.

Exception hierarchy for assistant engine operations.
"""

from typing import Any, Dict, Optional


class AssistantException(Exception):
    """Base exception for all assistant engine errors."""
    
    def __init__(
        self,
        message: str = "Assistant operation failed",
        error_code: str = "ASSISTANT_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class AssistantInputException(AssistantException):
    """Exception raised for invalid assistant inputs."""
    
    def __init__(
        self,
        message: str = "Invalid assistant input",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="ASSISTANT_INVALID_INPUT",
            details=details,
        )


class AssistantProcessingException(AssistantException):
    """Exception raised when assistant processing fails."""
    
    def __init__(
        self,
        message: str = "Assistant processing failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="ASSISTANT_PROCESSING_FAILED",
            details=details,
        )


class AssistantConfigException(AssistantException):
    """Exception raised for configuration errors."""
    
    def __init__(
        self,
        message: str = "Invalid assistant configuration",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="ASSISTANT_CONFIG_ERROR",
            details=details,
        )


class AssistantTimeoutException(AssistantException):
    """Exception raised when assistant operations time out."""
    
    def __init__(
        self,
        message: str = "Assistant operation timed out",
        timeout_seconds: float = 0.0,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.timeout_seconds = timeout_seconds
        super().__init__(
            message=message,
            error_code="ASSISTANT_TIMEOUT",
            details={**(details or {}), "timeout_seconds": timeout_seconds},
        )


class ConversationNotFoundException(AssistantException):
    """Exception raised when a conversation is not found."""
    
    def __init__(
        self,
        conversation_id: str = "",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.conversation_id = conversation_id
        super().__init__(
            message=f"Conversation not found: {conversation_id}",
            error_code="ASSISTANT_CONVERSATION_NOT_FOUND",
            details={**(details or {}), "conversation_id": conversation_id},
        )


class QueryNotSupportedException(AssistantException):
    """Exception raised when a query type is not supported."""
    
    def __init__(
        self,
        query_type: str = "",
        supported_types: Optional[list] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.query_type = query_type
        self.supported_types = supported_types or []
        super().__init__(
            message=f"Query type not supported: {query_type}",
            error_code="ASSISTANT_QUERY_NOT_SUPPORTED",
            details={
                **(details or {}),
                "query_type": query_type,
                "supported_types": self.supported_types,
            },
        )
