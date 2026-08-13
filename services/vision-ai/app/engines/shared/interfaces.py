"""Base interfaces for AI engines.

All engines must implement these interfaces to ensure consistency
and enable loose coupling through dependency inversion.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Generic, TypeVar

from .dto import EngineInput, EngineOutput

InputT = TypeVar("InputT", bound=EngineInput)
OutputT = TypeVar("OutputT", bound=EngineOutput)
EntityT = TypeVar("EntityT")


class IEngine(ABC, Generic[InputT, OutputT]):
    """Base interface for all AI engines.
    
    Defines the lifecycle and execution contract that all engines
    must implement. Engines are responsible for a single AI capability
    (detection, tracking, classification, etc.).
    
    Type Parameters:
        InputT: The input DTO type for this engine
        OutputT: The output DTO type for this engine
    """
    
    @abstractmethod
    async def initialize(self, config: Dict[str, Any]) -> None:
        """Initialize the engine with configuration.
        
        Args:
            config: Engine-specific configuration dictionary
            
        Raises:
            EngineException: If initialization fails
        """
        pass
    
    @abstractmethod
    async def start(self) -> None:
        """Start the engine and prepare for processing.
        
        Raises:
            EngineNotInitializedException: If engine is not initialized
            EngineException: If start fails
        """
        pass
    
    @abstractmethod
    async def process(self, input_data: InputT) -> OutputT:
        """Process input data and return results.
        
        Args:
            input_data: Engine-specific input data
            
        Returns:
            Engine-specific output data
            
        Raises:
            EngineNotInitializedException: If engine is not started
            EngineException: If processing fails
        """
        pass
    
    @abstractmethod
    async def stop(self) -> None:
        """Stop the engine and release resources.
        
        Raises:
            EngineException: If stop fails
        """
        pass
    
    @abstractmethod
    async def reset(self) -> None:
        """Reset the engine to its initial state.
        
        This clears any cached data and resets internal state
        without full reinitialization.
        
        Raises:
            EngineException: If reset fails
        """
        pass
    
    @abstractmethod
    async def configure(self, config: Dict[str, Any]) -> None:
        """Update engine configuration at runtime.
        
        Args:
            config: New configuration values
            
        Raises:
            EngineException: If configuration update fails
        """
        pass
    
    @property
    @abstractmethod
    def is_initialized(self) -> bool:
        """Check if the engine is initialized."""
        pass
    
    @property
    @abstractmethod
    def is_running(self) -> bool:
        """Check if the engine is running and ready to process."""
        pass
    
    @property
    @abstractmethod
    def engine_id(self) -> str:
        """Get the unique identifier for this engine instance."""
        pass
    
    @property
    @abstractmethod
    def engine_type(self) -> str:
        """Get the type of this engine (e.g., 'detection', 'tracking')."""
        pass


class IRepository(ABC, Generic[EntityT]):
    """Base interface for engine repositories.

    Repositories persist and retrieve engine domain entities.
    Concrete engine repositories extend this contract and declare
    their own domain-specific operations.

    Type Parameters:
        EntityT: The domain entity type managed by this repository
    """


class IController(ABC, Generic[InputT, OutputT]):
    """Base interface for engine controllers.

    Controllers orchestrate engine workflows, coordinating between
    engines, repositories, and event publishing. Concrete engine
    controllers extend this contract and declare their own
    domain-specific operations.

    Type Parameters:
        InputT: The input DTO type for this controller
        OutputT: The output DTO type for this controller
    """
