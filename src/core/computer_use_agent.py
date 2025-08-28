"""
Computer Use Agent
Specialized agent for browser testing and computer automation
"""

from typing import List, Dict, Any, Callable, Optional

from .base_agent import BaseAgent
from .computer_tools import ComputerTools


class ComputerUseAgent(BaseAgent):
    """
    Specialized agent for computer use tasks
    Handles browser testing, UI automation, and screen interaction
    """
    
    def __init__(
        self, 
        log_callback: Callable[[str], None] = None,
        model: str = "claude-3-5-sonnet-20241022",  # Will update to Claude 4 when available
        max_iterations: int = 15,
        maintain_history: bool = True,
        max_history_messages: int = 50,
        display_mode: str = "real",
        **display_kwargs
    ):
        super().__init__(
            agent_name="ComputerUse",
            log_callback=log_callback,
            model=model,
            max_iterations=max_iterations,
            maintain_history=maintain_history,
            max_history_messages=max_history_messages
        )
        
        # Initialize computer tools with display mode
        self.computer_tools = ComputerTools(
            log_callback=log_callback,
            display_mode=display_mode,
            **display_kwargs
        )
        
    def get_tools_config(self) -> List[Dict[str, Any]]:
        """Get computer use tools configuration"""
        screen_width, screen_height = self.computer_tools.get_screen_size()
        
        return [
            {
                "type": "computer_20250124",
                "name": "computer",
                "display_width_px": screen_width,
                "display_height_px": screen_height,
                "display_number": 1,
            }
        ]
        
    def get_system_prompt(self) -> str:
        """Get system prompt for computer use tasks"""
        return """You are a computer use agent specialized in browser testing and UI automation.

Your capabilities:
- Take screenshots to see the current state
- Click, type, and interact with any UI elements
- Navigate websites and applications
- Perform comprehensive testing workflows
- Verify UI states and content

Guidelines:
- Always take a screenshot first to understand the current state
- Be methodical - verify each action before proceeding
- Take screenshots after important actions to confirm results
- Provide clear explanations of what you observe and do
- If something doesn't work as expected, try alternative approaches
- Focus on the user's testing objectives
- When the task is complete, provide a summary and emit <stop>

Available actions:
- screenshot: Capture current screen state
- left_click: Click at specific coordinates
- right_click: Right-click for context menus
- double_click: Double-click on elements
- type: Enter text input
- key: Press keyboard keys (enter, tab, cmd+c, etc.)
- scroll: Scroll content up/down
- mouse_move: Position cursor
- left_click_drag: Drag elements
- wait: Pause for loading/animations

Task completion:
- When you have successfully completed the requested task, provide a clear summary
- Then emit <stop> on its own line to signal completion
- Do not continue working after emitting <stop>"""
        
    def get_beta_flags(self) -> List[str]:
        """Get required beta flags"""
        return ["computer-use-2025-01-24"]
        
    async def handle_tool_use(self, tool_name: str, tool_input: Dict[str, Any], tool_use_id: str) -> Dict[str, Any]:
        """Handle computer tool use requests"""
        if tool_name == "computer":
            # Execute computer action
            action = tool_input.get("action", "")
            result = self.computer_tools.execute_action(action, **tool_input)
            
            # Format result for Claude
            return self._format_tool_result(result, tool_use_id)
        else:
            # Unknown tool
            return {
                "type": "tool_result",
                "tool_use_id": tool_use_id,
                "content": f"Error: Unknown tool '{tool_name}'"
            }
            
    def _format_tool_result(self, result: Dict[str, Any], tool_use_id: str) -> Dict[str, Any]:
        """Format tool execution result for Claude"""
        if result["success"]:
            if "screenshot" in result:
                # Return screenshot as image
                content = [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": result["screenshot"]
                        }
                    }
                ]
            else:
                # Return text result
                content = result["message"]
        else:
            content = f"Error: {result['message']}"
            
        return {
            "type": "tool_result",
            "tool_use_id": tool_use_id,
            "content": content
        }
        
    async def run_browser_test(self, test_description: str, url: Optional[str] = None) -> bool:
        """
        Run a browser test with optional URL
        Specialized method for browser testing workflows
        """
        try:
            # Open browser if URL provided
            if url:
                self.computer_tools.open_browser(url)
            else:
                self.computer_tools.open_browser()  # Default to Google
                
            # Create enhanced prompt for browser testing
            enhanced_prompt = f"""I want you to help me test a website. Here's what I want to test:

{test_description}

Please help me perform this test step by step:

1. Start by coming up wi

Be thorough and methodical in your approach."""

            # Run the conversation
            success, messages = await self.run_conversation(enhanced_prompt)
            
            if success:
                self.log("✅ Browser test completed successfully!")
            else:
                self.log("❌ Browser test failed or encountered errors")
                
            return success
            
        except Exception as e:
            self.log(f"❌ Browser test execution failed: {str(e)}")
            return False
            
    async def run_ui_automation(self, task_description: str) -> bool:
        """
        Run general UI automation task
        For non-browser UI interactions
        """
        try:
            enhanced_prompt = f"""I need you to help me with a UI automation task:

{task_description}

Please approach this systematically:

1. Take a screenshot to understand the current UI state
2. Break down the task into clear steps
3. Execute each step carefully
4. Verify results with screenshots
5. Provide clear feedback on what you accomplish

Focus on accuracy and provide detailed explanations of your actions."""

            # Run the conversation
            success, messages = await self.run_conversation(enhanced_prompt)
            
            if success:
                self.log("✅ UI automation completed successfully!")
            else:
                self.log("❌ UI automation failed or encountered errors")
                
            return success
            
        except Exception as e:
            self.log(f"❌ UI automation execution failed: {str(e)}")
            return False