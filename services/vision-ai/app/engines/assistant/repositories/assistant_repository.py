"""Assistant engine repository interface.

Repository contract for assistant operations.
"""

from abc import abstractmethod
from typing import Dict, List, Optional
from uuid import UUID

from ...shared.interfaces import IRepository
from ..entities.assistant_entity import AssistantResponse, Conversation


class IAssistantRepository(IRepository[AssistantResponse]):
    """Repository interface for assistant responses and conversations."""
    
    @abstractmethod
    async def save_response(
        self, 
        response: AssistantResponse
    ) -> AssistantResponse:
        """Save an assistant response.
        
        Args:
            response: The response to save
            
        Returns:
            The saved response
        """
        pass
    
    @abstractmethod
    async def get_response_by_id(
        self, 
        response_id: UUID
    ) -> Optional[AssistantResponse]:
        """Get a response by ID.
        
        Args:
            response_id: The response identifier
            
        Returns:
            The response if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def get_responses_by_conversation(
        self, 
        conversation_id: str,
        limit: int = 100,
    ) -> List[AssistantResponse]:
        """Get all responses for a conversation.
        
        Args:
            conversation_id: The conversation identifier
            limit: Maximum number of results
            
        Returns:
            List of responses
        """
        pass
    
    @abstractmethod
    async def create_conversation(
        self, 
        conversation_id: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Conversation:
        """Create a new conversation.
        
        Args:
            conversation_id: Unique conversation identifier
            context: Initial context
            
        Returns:
            The created conversation
        """
        pass
    
    @abstractmethod
    async def get_conversation(
        self, 
        conversation_id: str
    ) -> Optional[Conversation]:
        """Get a conversation by ID.
        
        Args:
            conversation_id: The conversation identifier
            
        Returns:
            The conversation if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def update_conversation(
        self, 
        conversation: Conversation
    ) -> Conversation:
        """Update a conversation.
        
        Args:
            conversation: The conversation to update
            
        Returns:
            The updated conversation
        """
        pass
    
    @abstractmethod
    async def delete_conversation(
        self, 
        conversation_id: str
    ) -> bool:
        """Delete a conversation.
        
        Args:
            conversation_id: The conversation identifier
            
        Returns:
            True if deleted, False otherwise
        """
        pass
    
    @abstractmethod
    async def get_recent_conversations(
        self, 
        limit: int = 100
    ) -> List[Conversation]:
        """Get recent conversations.
        
        Args:
            limit: Maximum number of results
            
        Returns:
            List of recent conversations
        """
        pass
