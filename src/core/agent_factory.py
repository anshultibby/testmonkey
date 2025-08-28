"""
Agent Factory
Creates and manages different types of Claude agents
"""

from typing import Dict, Any, Callable, Optional, Type
from enum import Enum

from .base_agent import BaseAgent
from .computer_use_agent import ComputerUseAgent


class AgentType(Enum):
    """Available agent types"""
    COMPUTER_USE = "computer_use"
    # Future agent types can be added here:
    # TEXT_ANALYSIS = "text_analysis"
    # CODE_REVIEW = "code_review"
    # DATA_ANALYSIS = "data_analysis"


class AgentFactory:
    """
    Factory for creating and managing Claude agents
    Supports multiple agent types and configurations
    """
    
    # Registry of available agent classes
    _agent_registry: Dict[AgentType, Type[BaseAgent]] = {
        AgentType.COMPUTER_USE: ComputerUseAgent,
    }
    
    # Claude 4 model configurations
    _claude_4_models = {
        "claude-4": "claude-sonnet-4-20250514",  # Updated to correct model name
        "claude-4-turbo": "claude-4-turbo-20250101",  # Placeholder
    }
    
    # Current available models
    _available_models = {
        "claude-sonnet-4": "claude-sonnet-4-20250514",
        "claude-3.5-sonnet": "claude-3-5-sonnet-20241022",
        "claude-3.5-haiku": "claude-3-5-haiku-20241022",
        "claude-3-opus": "claude-3-opus-20240229",
    }
    
    @classmethod
    def create_agent(
        cls,
        agent_type: AgentType,
        log_callback: Callable[[str], None] = None,
        model: Optional[str] = None,
        max_iterations: int = 15,
        maintain_history: bool = True,
        max_history_messages: int = 50,
        display_mode: str = "real",
        **kwargs
    ) -> BaseAgent:
        """
        Create an agent of the specified type
        
        Args:
            agent_type: Type of agent to create
            log_callback: Logging function
            model: Claude model to use (defaults to best available)
            max_iterations: Maximum conversation iterations
            **kwargs: Additional agent-specific parameters
        """
        if agent_type not in cls._agent_registry:
            raise ValueError(f"Unknown agent type: {agent_type}")
            
        # Get agent class
        agent_class = cls._agent_registry[agent_type]
        
        # Determine model to use
        if model is None:
            model = cls.get_default_model()
        else:
            model = cls.resolve_model_name(model)
            
        # Create agent instance
        agent = agent_class(
            log_callback=log_callback,
            model=model,
            max_iterations=max_iterations,
            maintain_history=maintain_history,
            max_history_messages=max_history_messages,
            display_mode=display_mode,
            **kwargs
        )
        
        return agent
        
    @classmethod
    def create_computer_use_agent(
        cls,
        log_callback: Callable[[str], None] = None,
        model: Optional[str] = None,
        **kwargs
    ) -> ComputerUseAgent:
        """
        Convenience method to create a computer use agent
        """
        return cls.create_agent(
            AgentType.COMPUTER_USE,
            log_callback=log_callback,
            model=model,
            **kwargs
        )
        
    @classmethod
    def get_available_models(cls) -> Dict[str, str]:
        """Get all available Claude models"""
        return {**cls._available_models, **cls._claude_4_models}
        
    @classmethod
    def get_default_model(cls) -> str:
        """Get the default/best available model"""
        # Prefer Claude 4 when available, fallback to Claude 3.5 Sonnet
        if "claude-4" in cls._claude_4_models:
            return cls._claude_4_models["claude-4"]
        return cls._available_models["claude-3.5-sonnet"]
        
    @classmethod
    def resolve_model_name(cls, model_name: str) -> str:
        """
        Resolve a friendly model name to the actual model identifier
        
        Args:
            model_name: Friendly name like "claude-4" or "claude-3.5-sonnet"
            
        Returns:
            Actual model identifier for API calls
        """
        all_models = cls.get_available_models()
        
        if model_name in all_models:
            return all_models[model_name]
        elif model_name in all_models.values():
            return model_name  # Already a full model identifier
        else:
            raise ValueError(f"Unknown model: {model_name}. Available: {list(all_models.keys())}")
            
    @classmethod
    def register_agent_type(cls, agent_type: AgentType, agent_class: Type[BaseAgent]):
        """
        Register a new agent type
        Allows for extending the factory with custom agents
        """
        cls._agent_registry[agent_type] = agent_class
        
    @classmethod
    def get_supported_agent_types(cls) -> list[AgentType]:
        """Get list of supported agent types"""
        return list(cls._agent_registry.keys())
        
    @classmethod
    def update_claude_4_models(cls, models: Dict[str, str]):
        """
        Update Claude 4 model configurations when they become available
        
        Args:
            models: Dictionary of model names to identifiers
        """
        cls._claude_4_models.update(models)


# Convenience functions for common use cases
def create_computer_agent(log_callback: Callable[[str], None] = None) -> ComputerUseAgent:
    """Create a computer use agent with default settings"""
    return AgentFactory.create_computer_use_agent(log_callback=log_callback)


def create_claude_4_agent(log_callback: Callable[[str], None] = None) -> ComputerUseAgent:
    """Create a computer use agent with Claude 4 (when available)"""
    return AgentFactory.create_computer_use_agent(
        log_callback=log_callback,
        model="claude-4"  # Will fallback to best available if Claude 4 not ready
    )
