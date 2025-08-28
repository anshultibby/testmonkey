"""
Computer Tools Implementation
Handles all computer use tool actions (screenshot, click, type, etc.)
"""

import base64
import io
import subprocess
import time
from typing import Dict, Any, Tuple

import pyautogui
from PIL import Image
from .display_backends import create_display_backend, DisplayBackend


class ComputerTools:
    """
    Handles execution of computer use tool actions
    Clean separation of tool logic from agent loop
    """
    
    def __init__(self, log_callback=None, display_mode: str = "real", **display_kwargs):
        self.log_callback = log_callback or print
        
        # Create display backend
        self.display_backend = create_display_backend(
            backend_type=display_mode, 
            log_callback=log_callback,
            **display_kwargs
        )
        
        self.screen_size = self.display_backend.get_screen_size()
        self.log(f"🖥️ Using {display_mode} display mode ({self.screen_size[0]}x{self.screen_size[1]})")
        
    def log(self, message: str):
        """Log a message"""
        self.log_callback(message)
        
    def take_screenshot(self) -> str:
        """Take a screenshot and return as base64 string"""
        screenshot_b64 = self.display_backend.take_screenshot()
        if screenshot_b64:
            self.log("📸 Screenshot captured")
        return screenshot_b64
            
    def execute_action(self, action: str, **params) -> Dict[str, Any]:
        """
        Execute a computer action based on Claude's request
        Returns result dict with success status and data
        """
        try:
            result = {"success": True, "message": ""}
            
            if action == "screenshot":
                screenshot_b64 = self.take_screenshot()
                if screenshot_b64:
                    result["screenshot"] = screenshot_b64
                    result["message"] = "Screenshot captured"
                else:
                    result["success"] = False
                    result["message"] = "Failed to capture screenshot"
                    
            elif action == "left_click":
                coordinate = params.get("coordinate", [0, 0])
                x, y = coordinate
                self.log(f"🖱️ Left clicking at ({x}, {y})")
                success = self.display_backend.click(x, y, "left")
                if not success:
                    result["success"] = False
                    result["message"] = f"Failed to left click at ({x}, {y})"
                else:
                    result["message"] = f"Left clicked at ({x}, {y})"
                
            elif action == "right_click":
                coordinate = params.get("coordinate", [0, 0])
                x, y = coordinate
                self.log(f"🖱️ Right clicking at ({x}, {y})")
                success = self.display_backend.click(x, y, "right")
                if not success:
                    result["success"] = False
                    result["message"] = f"Failed to right click at ({x}, {y})"
                else:
                    result["message"] = f"Right clicked at ({x}, {y})"
                
            elif action == "double_click":
                coordinate = params.get("coordinate", [0, 0])
                x, y = coordinate
                self.log(f"🖱️ Double clicking at ({x}, {y})")
                success = self.display_backend.double_click(x, y)
                if not success:
                    result["success"] = False
                    result["message"] = f"Failed to double click at ({x}, {y})"
                else:
                    result["message"] = f"Double clicked at ({x}, {y})"
                
            elif action == "type":
                text = params.get("text", "")
                self.log(f"⌨️ Typing: {text}")
                success = self.display_backend.type_text(text)
                if not success:
                    result["success"] = False
                    result["message"] = f"Failed to type: {text}"
                else:
                    result["message"] = f"Typed: {text}"
                
            elif action == "key":
                key = params.get("key", "")
                self.log(f"⌨️ Pressing key: {key}")
                success = self.display_backend.press_key(key)
                if not success:
                    result["success"] = False
                    result["message"] = f"Failed to press key: {key}"
                else:
                    result["message"] = f"Pressed key: {key}"
                
            elif action == "scroll":
                coordinate = params.get("coordinate", [self.screen_size[0]//2, self.screen_size[1]//2])
                scroll_direction = params.get("scroll_direction", "down")
                amount = params.get("amount", 3)
                
                x, y = coordinate
                scroll_clicks = amount if scroll_direction == "up" else -amount
                success = self.display_backend.scroll(x, y, scroll_clicks)
                
                if not success:
                    result["success"] = False
                    result["message"] = f"Failed to scroll {scroll_direction}"
                else:
                    self.log(f"📜 Scrolled {scroll_direction} {amount} units at ({x}, {y})")
                    result["message"] = f"Scrolled {scroll_direction} {amount} units"
                
            elif action == "mouse_move":
                coordinate = params.get("coordinate", [0, 0])
                x, y = coordinate
                self.log(f"🖱️ Moving mouse to ({x}, {y})")
                success = self.display_backend.move_mouse(x, y)
                if not success:
                    result["success"] = False
                    result["message"] = f"Failed to move mouse to ({x}, {y})"
                else:
                    result["message"] = f"Moved mouse to ({x}, {y})"
                
            elif action == "left_click_drag":
                start_coordinate = params.get("start_coordinate", [0, 0])
                end_coordinate = params.get("end_coordinate", [0, 0])
                x1, y1 = start_coordinate
                x2, y2 = end_coordinate
                self.log(f"🖱️ Dragging from ({x1}, {y1}) to ({x2}, {y2})")
                success = self.display_backend.drag(x1, y1, x2, y2)
                if not success:
                    result["success"] = False
                    result["message"] = f"Failed to drag from ({x1}, {y1}) to ({x2}, {y2})"
                else:
                    result["message"] = f"Dragged from ({x1}, {y1}) to ({x2}, {y2})"
                
            elif action == "wait":
                duration = params.get("duration", 1)
                self.log(f"⏳ Waiting {duration} seconds")
                time.sleep(duration)
                result["message"] = f"Waited {duration} seconds"
                
            else:
                self.log(f"❓ Unknown action: {action}")
                result["success"] = False
                result["message"] = f"Unknown action: {action}"
                
            return result
            
        except Exception as e:
            self.log(f"❌ Action '{action}' failed: {str(e)}")
            return {
                "success": False,
                "message": f"Action '{action}' failed: {str(e)}"
            }
            
    def open_browser(self, url: str = "https://google.com"):
        """Open browser to a specific URL"""
        try:
            self.log(f"🌐 Opening browser to {url}")
            subprocess.run(['open', url], check=True)
            time.sleep(3)  # Wait for browser to load
            self.log("✅ Browser opened")
        except Exception as e:
            self.log(f"❌ Failed to open browser: {str(e)}")
            
    def get_screen_size(self) -> Tuple[int, int]:
        """Get screen dimensions"""
        return self.screen_size
