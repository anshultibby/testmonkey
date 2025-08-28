#!/usr/bin/env python3
"""
Test script for Claude Agent Loop
Simple test to verify the implementation works
"""

import asyncio
import os
import sys

# Add src to path
sys.path.insert(0, 'src')

from core.agent_factory import AgentFactory, AgentType

async def test_agent():
    """Test the new agent system with a simple task"""
    
    # Check for API key
    if not os.getenv('ANTHROPIC_API_KEY'):
        print("❌ Please set ANTHROPIC_API_KEY in your .env file")
        return
        
    print("🐒 Testing New Agent System...")
    
    # Create computer use agent
    agent = AgentFactory.create_agent(AgentType.COMPUTER_USE)
    
    # Simple test - take a screenshot and describe what's on screen
    test_description = "Take a screenshot and tell me what you see on the screen. When done, emit <stop>."
    
    try:
        success = await agent.run_browser_test(test_description)
        
        if success:
            print("✅ Claude agent test completed successfully!")
        else:
            print("❌ Claude agent test failed")
            
    except Exception as e:
        print(f"❌ Test error: {e}")

if __name__ == "__main__":
    asyncio.run(test_agent())
