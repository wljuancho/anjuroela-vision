"""Assistant engine controller interface.

Controller contract for assistant operations.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional

from ...shared.interfaces import IController
from ..contracts.dto.assistant_dto import AssistantInput, AssistantOutput


class IAssistantController(IController[AssistantInput, AssistantOutput]):
    """Controller interface for assistant operations."""
    
    @abstractmethod
    async def process_query(self, input_data: AssistantInput) -> AssistantOutput:
        """Process a natural language query.
        
        Args:
            input_data: Assistant input containing the query
            
        Returns:
            Assistant output with the response
            
        Raises:
            AssistantException: If query processing fails
        """
        pass
    
    @abstractmethod
    async def start_conversation(
        self, 
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Start a new conversation.
        
        Args:
            context: Optional context for the conversation
            
        Returns:
            Conversation ID
        """
        pass
    
    @abstractmethod
    async def end_conversation(self, conversation_id: str) -> None:
        """End a conversation.
        
        Args:
            conversation_id: The conversation to end
        """
        pass
    
    @abstractmethod
    async def get_conversation_history(
        self, 
        conversation_id: str,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Get the conversation history.
        
        Args:
            conversation_id: The conversation identifier
            limit: Maximum number of messages
            
        Returns:
            List of conversation messages
        """
        pass
    
    @abstractmethod
    async def get_supported_query_types(self) -> List[str]:
        """Get list of supported query types.
        
        Returns:
            List of query type names
        """
        pass
    
    @abstractmethod
    async def get_suggestions(
        self, 
        conversation_id: str
    ) -> List[str]:
        """Get suggested follow-up questions.
        
        Args:
            conversation_id: The conversation identifier
            
        Returns:
            List of suggested questions
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> Dict[str, Any]:
        """Perform a health check on the assistant engine.
        
        Returns:
            Health check results
        """
        pass
