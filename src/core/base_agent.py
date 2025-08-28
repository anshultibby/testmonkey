"""
Base Agent Class
Foundation for all Claude-based agents in TestMonkey
"""

import os
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Callable, Optional, Tuple

from anthropic import Anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class BaseAgent(ABC):
    """
    Abstract base class for all Claude agents
    Provides common functionality and interface
    """
    
    def __init__(
        self, 
        agent_name: str,
        log_callback: Callable[[str], None] = None,
        model: str = "claude-sonnet-4-20250514",
        max_iterations: int = 15,
        maintain_history: bool = True,
        max_history_messages: int = 50
    ):
        self.agent_name = agent_name
        self.log_callback = log_callback or print
        self.model = model
        self.max_iterations = max_iterations
        self.client = None
        
        # Conversation history management
        self.maintain_history = maintain_history
        self.max_history_messages = max_history_messages
        self.conversation_history = []  # Persistent conversation history
        
    def log(self, message: str):
        """Log a message with agent name prefix"""
        self.log_callback(f"[{self.agent_name}] {message}")
        
    def initialize(self) -> bool:
        """Initialize Claude client"""
        try:
            api_key = os.getenv('ANTHROPIC_API_KEY')
            if not api_key:
                self.log("❌ Error: ANTHROPIC_API_KEY not found in .env file")
                return False
                
            self.client = Anthropic(api_key=api_key)
            self.log(f"✅ Agent initialized with model: {self.model}")
            return True
            
        except Exception as e:
            self.log(f"❌ Failed to initialize: {str(e)}")
            return False
            
    @abstractmethod
    def get_tools_config(self) -> List[Dict[str, Any]]:
        """Get the tools configuration for this agent"""
        pass
        
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Get the system prompt for this agent"""
        pass
        
    def get_base_system_prompt(self) -> str:
        """Get the base system prompt with stop mechanism"""
        BASE_SYSTEM_PROMPT = """
Base Guidelines:
1. Stopping: 
- Emit <stop> when the task is complete.
- If the task cannot be completed, explain why and then emit <stop>
- Make sure you try your best to reach the goal defined by the user.

2. Thinking:
- Feel free to think about the task and what are the steps you can take to complete the task.
- You can spend a turn doing just a planning iteration where you think out loud.
"""
        
    @abstractmethod
    def get_beta_flags(self) -> List[str]:
        """Get required beta flags for this agent"""
        pass
        
    @abstractmethod
    async def handle_tool_use(self, tool_name: str, tool_input: Dict[str, Any], tool_use_id: str) -> Dict[str, Any]:
        """Handle tool use requests from Claude"""
        pass
        
    def add_to_history(self, messages: List[Dict[str, Any]]):
        """Add messages to persistent conversation history"""
        if not self.maintain_history:
            return
            
        self.conversation_history.extend(messages)
        
        # Trim history if it gets too long
        if len(self.conversation_history) > self.max_history_messages:
            # Keep the most recent messages
            self.conversation_history = self.conversation_history[-self.max_history_messages:]
            self.log(f"📝 Trimmed conversation history to {self.max_history_messages} messages")
            
    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """Get the current conversation history"""
        return self.conversation_history.copy()
        
    def clear_conversation_history(self):
        """Clear the conversation history"""
        self.conversation_history = []
        self.log("🗑️ Conversation history cleared")
        
    def get_history_summary(self) -> str:
        """Get a summary of conversation history"""
        if not self.conversation_history:
            return "No conversation history"
            
        user_messages = 0
        assistant_messages = 0
        function_results = 0
        
        for msg in self.conversation_history:
            if msg["role"] == "user":
                # Check if this is a tool result message
                content = msg.get("content", [])
                if isinstance(content, list) and len(content) > 0:
                    if isinstance(content[0], dict) and content[0].get("type") == "tool_result":
                        function_results += 1
                    else:
                        user_messages += 1
                else:
                    user_messages += 1
            elif msg["role"] == "assistant":
                assistant_messages += 1
        
        parts = [f"{user_messages} user", f"{assistant_messages} assistant"]
        if function_results > 0:
            parts.append(f"{function_results} function results")
            
        summary = f"History: {len(self.conversation_history)} messages ({', '.join(parts)})"
        
        # Add detailed breakdown with line breaks for better readability
        if self.conversation_history:
            summary += "\n" + "─" * 40
            for i, msg in enumerate(self.conversation_history[-5:], start=max(1, len(self.conversation_history)-4)):  # Show last 5 messages
                role = msg["role"]
                content = msg["content"]
                
                if isinstance(content, list) and len(content) > 0 and isinstance(content[0], dict):
                    if content[0].get("type") == "tool_result":
                        summary += f"\n{i:2d}. 🔧 Function Result"
                    elif content[0].get("type") == "tool_use":
                        tool_name = content[0].get("name", "unknown")
                        summary += f"\n{i:2d}. 🤖 Assistant (used {tool_name})"
                    else:
                        summary += f"\n{i:2d}. 🤖 Assistant"
                elif role == "user":
                    preview = str(content)[:50] + "..." if len(str(content)) > 50 else str(content)
                    summary += f"\n{i:2d}. 👤 User: {preview}"
                else:
                    summary += f"\n{i:2d}. 🤖 Assistant"
                    
        return summary
        
    async def run_conversation(
        self, 
        initial_message: str,
        max_tokens: int = 4096,
        system_prompt: Optional[str] = None
    ) -> Tuple[bool, List[Dict[str, Any]]]:
        """
        Run a conversation with Claude
        Returns (success, conversation_messages)
        """
        if not self.initialize():
            return False, []
            
        self.log(f"🚀 Starting conversation")
        
        # Combine base system prompt with agent-specific prompt
        base_prompt = self.get_base_system_prompt()
        agent_prompt = system_prompt or self.get_system_prompt()
        system = f"{base_prompt}\n\n{agent_prompt}"
        
        # Initialize conversation with history
        if self.maintain_history and self.conversation_history:
            # Start with existing history
            messages = self.conversation_history.copy()
            messages.append({"role": "user", "content": initial_message})
            self.log(f"📚 Starting conversation with {len(self.conversation_history)} previous messages")
        else:
            # Start fresh conversation
            messages = [{"role": "user", "content": initial_message}]
            
        tools = self.get_tools_config()
        beta_flags = self.get_beta_flags()
        
        iterations = 0
        
        try:
            while iterations < self.max_iterations:
                iterations += 1
                self.log(f"🔄 Conversation iteration {iterations}")
                
                # Prepare API call parameters
                api_params = {
                    "model": self.model,
                    "max_tokens": max_tokens,
                    "messages": messages,
                    "system": system
                }
                
                # Add tools if available
                if tools:
                    api_params["tools"] = tools
                    
                # Add beta flags if needed
                if beta_flags:
                    api_params["betas"] = beta_flags
                
                # Call Claude API
                if beta_flags:
                    response = self.client.beta.messages.create(**api_params)
                else:
                    response = self.client.messages.create(**api_params)
                
                # Add Claude's response to conversation
                response_content = response.content
                messages.append({"role": "assistant", "content": response_content})
                
                # Check for stop signal in any text blocks
                has_stop_signal = False
                for block in response_content:
                    if block.type == "text" and "<stop>" in block.text:
                        has_stop_signal = True
                        self.log("🛑 Claude emitted <stop> signal - task completed")
                        break
                
                # If stop signal found, end conversation
                if has_stop_signal:
                    self.log("✅ Conversation completed - stop signal received")
                    # Update persistent history
                    if self.maintain_history:
                        self.conversation_history = messages.copy()
                    return True, messages
                
                # Process any tool use requests
                tool_results = []
                
                for block in response_content:
                    if block.type == "tool_use":
                        tool_name = block.name
                        tool_input = block.input
                        
                        self.log(f"🔧 Claude requested tool: {tool_name}")
                        
                        # Handle tool use through subclass
                        tool_result = await self.handle_tool_use(tool_name, tool_input, block.id)
                        tool_results.append(tool_result)
                    
                # Add tool results to conversation for next iteration
                if tool_results:
                    # Each tool result gets its own message with proper role
                    for tool_result in tool_results:
                        messages.append({
                            "role": "user", 
                            "content": [tool_result]
                        })
                    
            # Reached max iterations
            self.log("⚠️ Conversation reached maximum iterations")
            # Update persistent history even if we hit max iterations
            if self.maintain_history:
                self.conversation_history = messages.copy()
            return True, messages
            
        except Exception as e:
            self.log(f"❌ Conversation failed: {str(e)}")
            # Update persistent history even on failure
            if self.maintain_history:
                self.conversation_history = messages.copy()
            return False, messages
