#!/usr/bin/env python3
"""
Example: Conversation History with Agents
Demonstrates how agents maintain conversation history across multiple interactions
"""

import asyncio
import os
import sys

# Add src to path
sys.path.insert(0, 'src')

from core.agent_factory import AgentFactory, AgentType


async def demonstrate_conversation_history():
    """Demonstrate persistent conversation history"""
    
    # Check for API key
    if not os.getenv('ANTHROPIC_API_KEY'):
        print("❌ Please set ANTHROPIC_API_KEY in your .env file")
        return
        
    print("🐒 TestMonkey Conversation History Demo")
    print("=" * 50)
    
    # Create agent with history enabled
    agent = AgentFactory.create_agent(
        AgentType.COMPUTER_USE,
        maintain_history=True,
        max_history_messages=20  # Keep last 20 messages
    )
    
    print(f"📚 Initial history: {agent.get_history_summary()}")
    print()
    
    # First conversation
    print("🔄 Conversation 1: Initial screenshot")
    success1, messages1 = await agent.run_conversation(
        "Take a screenshot and briefly describe what you see. When done, emit <stop>."
    )
    print(f"Result: {'✅ Success' if success1 else '❌ Failed'}")
    print(f"📚 After conversation 1: {agent.get_history_summary()}")
    print()
    
    # Second conversation - should remember the previous context
    print("🔄 Conversation 2: Follow-up question")
    success2, messages2 = await agent.run_conversation(
        "Based on what you saw in the previous screenshot, can you identify any specific applications that are running? Emit <stop> when done."
    )
    print(f"Result: {'✅ Success' if success2 else '❌ Failed'}")
    print(f"📚 After conversation 2: {agent.get_history_summary()}")
    print()
    
    # Third conversation - continuing the context
    print("🔄 Conversation 3: Another follow-up")
    success3, messages3 = await agent.run_conversation(
        "Now take another screenshot to see if anything has changed since our first screenshot. Compare and tell me what's different. Emit <stop> when done."
    )
    print(f"Result: {'✅ Success' if success3 else '❌ Failed'}")
    print(f"📚 After conversation 3: {agent.get_history_summary()}")
    print()
    
    # Show history management
    print("🗂️ History Management:")
    history = agent.get_conversation_history()
    print(f"  Total messages in history: {len(history)}")
    
    # Clear history
    agent.clear_conversation_history()
    print(f"  After clearing: {agent.get_history_summary()}")
    print()
    
    # New conversation after clearing history
    print("🔄 Conversation 4: After history clear")
    success4, messages4 = await agent.run_conversation(
        "Take a screenshot. You should not remember our previous conversations now. Emit <stop> when done."
    )
    print(f"Result: {'✅ Success' if success4 else '❌ Failed'}")
    print(f"📚 After conversation 4: {agent.get_history_summary()}")
    print()
    
    print("🎉 Conversation history demo completed!")
    print()
    print("Key benefits of conversation history:")
    print("  ✅ Agents remember previous interactions")
    print("  ✅ Context builds up over multiple conversations")
    print("  ✅ More natural, continuous interactions")
    print("  ✅ Automatic history trimming prevents memory issues")
    print("  ✅ Can clear history when needed for fresh start")


async def demonstrate_no_history():
    """Demonstrate agent without history for comparison"""
    
    print("🔄 Comparison: Agent WITHOUT history")
    print("-" * 30)
    
    # Create agent with history disabled
    agent_no_history = AgentFactory.create_agent(
        AgentType.COMPUTER_USE,
        maintain_history=False  # Disable history
    )
    
    # First conversation
    print("Conversation 1 (no history):")
    success1, _ = await agent_no_history.run_conversation(
        "Take a screenshot and describe what you see. Emit <stop> when done."
    )
    print(f"Result: {'✅ Success' if success1 else '❌ Failed'}")
    
    # Second conversation - won't remember the first
    print("Conversation 2 (no history):")
    success2, _ = await agent_no_history.run_conversation(
        "What did you see in the previous screenshot?"  # This won't work without history
    )
    print(f"Result: {'✅ Success' if success2 else '❌ Failed'}")
    print("Note: Agent won't remember the previous screenshot without history")
    print()


async def main():
    """Run the demonstration"""
    try:
        await demonstrate_conversation_history()
        await demonstrate_no_history()
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())
