"""Assistant engine service base class.

Base service class for assistant engine operations.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional
from uuid import UUID

from ...shared.interfaces import IEngine
from ..contracts.dto.assistant_dto import AssistantInput, AssistantOutput, AssistantConfig
from ..contracts.exceptions.assistant_exceptions import (
    AssistantException,
    AssistantProcessingException,
    ConversationNotFoundException,
)
from ..entities.assistant_entity import AssistantResponse, Conversation


class AssistantService:
    """Base service class for assistant engines.
    
    Provides common functionality for assistant operations while
    delegating specific implementation to derived classes.
    """
    
    def __init__(self, config: Optional[AssistantConfig] = None):
        """Initialize the assistant service.
        
        Args:
            config: Optional configuration for the service
        """
        self._config = config or AssistantConfig()
        self._conversations: Dict[str, Conversation] = {}
    
    @property
    def config(self) -> AssistantConfig:
        """Get the service configuration."""
        return self._config
    
    async def process(self, input_data: AssistantInput) -> AssistantOutput:
        """Process assistant input and return output.
        
        This method validates input, processes the query, and
        returns the response.
        
        Args:
            input_data: The assistant input
            
        Returns:
            The assistant output
            
        Raises:
            AssistantException: If processing fails
        """
        await self._validate_input(input_data)
        
        if input_data.conversation_id:
            conversation = self._conversations.get(input_data.conversation_id)
            if not conversation:
                raise ConversationNotFoundException(input_data.conversation_id)
        
        return await self._process_query(input_data)
    
    @abstractmethod
    async def _process_query(
        self, 
        input_data: AssistantInput
    ) -> AssistantOutput:
        """Process the actual query.
        
        Args:
            input_data: The validated input
            
        Returns:
            The assistant output
        """
        pass
    
    async def _validate_input(self, input_data: AssistantInput) -> None:
        """Validate the assistant input.
        
        Args:
            input_data: The input to validate
            
        Raises:
            AssistantException: If validation fails
        """
        if not input_data.query:
            raise AssistantProcessingException("Query cannot be empty")
        
        if len(input_data.query) > self._config.max_response_length:
            raise AssistantProcessingException(
                f"Query exceeds maximum length of {self._config.max_response_length}"
            )
    
    def _get_or_create_conversation(
        self, 
        conversation_id: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Conversation:
        """Get or create a conversation.
        
        Args:
            conversation_id: The conversation identifier
            context: Optional context for new conversations
            
        Returns:
            The conversation
        """
        if conversation_id not in self._conversations:
            self._conversations[conversation_id] = Conversation(
                id=conversation_id,
                context=context or {},
            )
        return self._conversations[conversation_id]
    
    def _add_message_to_conversation(
        self,
        conversation_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Add a message to a conversation.
        
        Args:
            conversation_id: The conversation identifier
            role: Message role (user, assistant)
            content: Message content
            metadata: Optional metadata
        """
        if conversation_id in self._conversations:
            conversation = self._conversations[conversation_id]
            message = {
                "role": role,
                "content": content,
                "metadata": metadata or {},
            }
            conversation.messages.append(message)
    
    async def get_conversation_history(
        self, 
        conversation_id: str,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Get conversation history.
        
        Args:
            conversation_id: The conversation identifier
            limit: Maximum number of messages
            
        Returns:
            List of messages
        """
        conversation = self._conversations.get(conversation_id)
        if not conversation:
            return []
        return conversation.messages[-limit:]
    
    async def get_config(self) -> AssistantConfig:
        """Get the current configuration.
        
        Returns:
            Current configuration
        """
        return self._config
    
    async def update_config(self, config: AssistantConfig) -> None:
        """Update the service configuration.
        
        Args:
            config: New configuration
        """
        self._config = config
