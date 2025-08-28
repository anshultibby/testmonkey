#!/usr/bin/env python3
"""
Example: Using the New Agent System
Demonstrates different ways to use TestMonkey agents with <stop> mechanism
"""

import asyncio
import os
import sys

# Add src to path
sys.path.insert(0, 'src')

from core.agent_factory import AgentFactory, AgentType, create_computer_agent


async def example_basic_test():
    """Example: Basic browser test with stop mechanism"""
    print("🔍 Example 1: Basic Browser Test")
    
    # Create agent using factory
    agent = AgentFactory.create_agent(AgentType.COMPUTER_USE)
    
    # Run a simple test - agent will emit <stop> when done
    test_description = """
    Go to google.com and search for 'TestMonkey'. 
    Verify that search results appear.
    When complete, provide a summary and emit <stop>.
    """
    
    success = await agent.run_browser_test(test_description)
    print(f"Result: {'✅ Success' if success else '❌ Failed'}")
    print()


async def example_ui_automation():
    """Example: UI automation task"""
    print("🖱️ Example 2: UI Automation")
    
    # Create agent using convenience function
    agent = create_computer_agent()
    
    # Run UI automation task
    task_description = """
    Take a screenshot of the current desktop.
    Describe what applications and windows are visible.
    When done analyzing, emit <stop>.
    """
    
    success = await agent.run_ui_automation(task_description)
    print(f"Result: {'✅ Success' if success else '❌ Failed'}")
    print()


async def example_custom_conversation():
    """Example: Custom conversation with explicit stop handling"""
    print("💬 Example 3: Custom Conversation")
    
    agent = AgentFactory.create_agent(AgentType.COMPUTER_USE)
    
    # Custom conversation with specific instructions
    message = """
    I want you to help me test a login form. Here's what to do:
    
    1. Take a screenshot to see the current state
    2. Look for any login forms or login buttons
    3. If you find a login form, describe its elements
    4. If no login form is visible, try to navigate to a login page
    5. When you've completed the analysis, emit <stop>
    
    Remember: Only emit <stop> when the task is truly complete.
    """
    
    success, messages = await agent.run_conversation(message)
    print(f"Result: {'✅ Success' if success else '❌ Failed'}")
    print(f"Conversation had {len(messages)} messages")
    print()


async def example_multiple_agents():
    """Example: Using multiple agents for different tasks"""
    print("🤖 Example 4: Multiple Agents")
    
    # Create multiple agents for different purposes
    browser_agent = AgentFactory.create_agent(
        AgentType.COMPUTER_USE, 
        max_iterations=10
    )
    
    ui_agent = AgentFactory.create_agent(
        AgentType.COMPUTER_USE,
        max_iterations=5
    )
    
    # Task 1: Browser testing
    print("  Agent 1: Browser testing...")
    browser_task = "Take a screenshot and identify any web browsers that are open. Emit <stop> when done."
    success1 = await browser_agent.run_browser_test(browser_task)
    
    # Task 2: UI analysis  
    print("  Agent 2: UI analysis...")
    ui_task = "Analyze the desktop UI and count how many windows are visible. Emit <stop> when done."
    success2 = await ui_agent.run_ui_automation(ui_task)
    
    print(f"Browser Agent: {'✅ Success' if success1 else '❌ Failed'}")
    print(f"UI Agent: {'✅ Success' if success2 else '❌ Failed'}")
    print()


async def main():
    """Run all examples"""
    # Check for API key
    if not os.getenv('ANTHROPIC_API_KEY'):
        print("❌ Please set ANTHROPIC_API_KEY in your .env file")
        print("   Get your API key from: https://console.anthropic.com/")
        return
        
    print("🐒 TestMonkey Agent System Examples")
    print("=" * 50)
    print()
    
    try:
        await example_basic_test()
        await example_ui_automation()
        await example_custom_conversation()
        await example_multiple_agents()
        
        print("🎉 All examples completed!")
        
    except Exception as e:
        print(f"❌ Error running examples: {e}")


if __name__ == "__main__":
    asyncio.run(main())
