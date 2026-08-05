"""Assistant engine interface.

Defines the contract for assistant engines that can
process natural language queries and generate responses.
"""

from abc import abstractmethod
from typing import Any, Dict, List, Optional

from ...shared.interfaces import IEngine
from ..contracts.dto import AssistantInput, AssistantOutput


class IAssistantEngine(IEngine[AssistantInput, AssistantOutput]):
    """Interface for assistant engines.
    
    Assistant engines process natural language queries and
    generate contextual responses based on vision data.
    """
    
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
    async def set_context(
        self, 
        conversation_id: str,
        context: Dict[str, Any]
    ) -> None:
        """Set context for a conversation.
        
        Args:
            conversation_id: The conversation identifier
            context: Context data to set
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
