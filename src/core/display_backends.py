"""
Display Backend System
Supports both real screen and virtual display modes for TestMonkey
"""

import base64
import io
import os
import subprocess
import time
from abc import ABC, abstractmethod
from typing import Dict, Any, Tuple, Optional
import signal

import pyautogui
from PIL import Image


class DisplayBackend(ABC):
    """Abstract base class for display backends"""
    
    def __init__(self, log_callback=None):
        self.log_callback = log_callback or print
        
    def log(self, message: str):
        """Log a message"""
        self.log_callback(message)
    
    @abstractmethod
    def get_screen_size(self) -> Tuple[int, int]:
        """Get screen dimensions"""
        pass
    
    @abstractmethod
    def take_screenshot(self) -> str:
        """Take screenshot and return as base64"""
        pass
    
    @abstractmethod
    def click(self, x: int, y: int, button: str = "left") -> bool:
        """Click at coordinates"""
        pass
    
    @abstractmethod
    def double_click(self, x: int, y: int) -> bool:
        """Double click at coordinates"""
        pass
    
    @abstractmethod
    def type_text(self, text: str) -> bool:
        """Type text"""
        pass
    
    @abstractmethod
    def press_key(self, key: str) -> bool:
        """Press keyboard key"""
        pass
    
    @abstractmethod
    def scroll(self, x: int, y: int, clicks: int) -> bool:
        """Scroll at coordinates"""
        pass
    
    @abstractmethod
    def drag(self, start_x: int, start_y: int, end_x: int, end_y: int) -> bool:
        """Drag from start to end coordinates"""
        pass
    
    @abstractmethod
    def move_mouse(self, x: int, y: int) -> bool:
        """Move mouse to coordinates"""
        pass


class RealDisplayBackend(DisplayBackend):
    """Backend that uses the real physical display"""
    
    def __init__(self, log_callback=None):
        super().__init__(log_callback)
        
        # Configure pyautogui
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.2
        
    def get_screen_size(self) -> Tuple[int, int]:
        return pyautogui.size()
    
    def take_screenshot(self) -> str:
        try:
            screenshot = pyautogui.screenshot()
            buffer = io.BytesIO()
            screenshot.save(buffer, format='PNG')
            return base64.b64encode(buffer.getvalue()).decode()
        except Exception as e:
            self.log(f"❌ Screenshot failed: {str(e)}")
            return ""
    
    def click(self, x: int, y: int, button: str = "left") -> bool:
        try:
            if button == "right":
                pyautogui.rightClick(x, y)
            else:
                pyautogui.click(x, y)
            return True
        except Exception as e:
            self.log(f"❌ Click failed: {str(e)}")
            return False
    
    def double_click(self, x: int, y: int) -> bool:
        try:
            pyautogui.doubleClick(x, y)
            return True
        except Exception as e:
            self.log(f"❌ Double click failed: {str(e)}")
            return False
    
    def type_text(self, text: str) -> bool:
        try:
            pyautogui.write(text)
            return True
        except Exception as e:
            self.log(f"❌ Type failed: {str(e)}")
            return False
    
    def press_key(self, key: str) -> bool:
        try:
            pyautogui.press(key)
            return True
        except Exception as e:
            self.log(f"❌ Key press failed: {str(e)}")
            return False
    
    def scroll(self, x: int, y: int, clicks: int) -> bool:
        try:
            pyautogui.scroll(clicks, x, y)
            return True
        except Exception as e:
            self.log(f"❌ Scroll failed: {str(e)}")
            return False
    
    def drag(self, start_x: int, start_y: int, end_x: int, end_y: int) -> bool:
        try:
            pyautogui.drag(end_x - start_x, end_y - start_y, duration=0.5)
            return True
        except Exception as e:
            self.log(f"❌ Drag failed: {str(e)}")
            return False
    
    def move_mouse(self, x: int, y: int) -> bool:
        try:
            pyautogui.moveTo(x, y)
            return True
        except Exception as e:
            self.log(f"❌ Mouse move failed: {str(e)}")
            return False


class VirtualDisplayBackend(DisplayBackend):
    """Backend that uses a virtual display (Xvfb)"""
    
    def __init__(self, log_callback=None, display_num: int = 99, width: int = 1920, height: int = 1080):
        super().__init__(log_callback)
        
        self.display_num = display_num
        self.width = width
        self.height = height
        self.display_env = f":{display_num}"
        self.xvfb_process = None
        self.browser_process = None
        
        # Start virtual display
        self._start_virtual_display()
        
        # Set environment for this process
        os.environ['DISPLAY'] = self.display_env
        
        # Configure pyautogui for virtual display
        pyautogui.FAILSAFE = False  # Disable failsafe for virtual display
        pyautogui.PAUSE = 0.1  # Faster for virtual
        
        # Start a browser in the virtual display
        self._start_browser()
        
    def _start_virtual_display(self):
        """Start virtual display (Xvfb on Linux, alternative on macOS)"""
        try:
            import platform
            system = platform.system()
            
            if system == "Darwin":  # macOS
                # On macOS, we'll use a different approach
                self.log("🍎 macOS detected - using alternative virtual display method")
                
                # Try to use XQuartz if available
                xquartz_check = subprocess.run(['which', 'Xvfb'], capture_output=True)
                if xquartz_check.returncode != 0:
                    # Fallback to a simulated approach for macOS
                    self.log("⚠️ XQuartz/Xvfb not found. Install with:")
                    self.log("   brew install --cask xquartz")
                    self.log("   Then restart your terminal and try again")
                    raise Exception("XQuartz required for virtual display on macOS")
            
            # Kill any existing display
            subprocess.run(['pkill', '-f', f'Xvfb {self.display_env}'], 
                         capture_output=True)
            time.sleep(1)
            
            # Start Xvfb
            cmd = [
                'Xvfb', self.display_env,
                '-screen', '0', f'{self.width}x{self.height}x24',
                '-ac', '+extension', 'GLX'
            ]
            
            self.xvfb_process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            
            # Wait for display to start
            time.sleep(2)
            
            # Verify display is running
            result = subprocess.run(
                ['xdpyinfo', '-display', self.display_env],
                capture_output=True
            )
            
            if result.returncode == 0:
                self.log(f"🖥️ Virtual display started: {self.display_env} ({self.width}x{self.height})")
            else:
                raise Exception("Failed to verify virtual display")
                
        except Exception as e:
            self.log(f"❌ Failed to start virtual display: {str(e)}")
            raise
    
    def _start_browser(self):
        """Start a browser in the virtual display"""
        try:
            # Start Firefox in virtual display
            env = os.environ.copy()
            env['DISPLAY'] = self.display_env
            
            self.browser_process = subprocess.Popen([
                'firefox', '--new-instance', '--no-remote',
                'about:blank'
            ], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            time.sleep(3)  # Wait for browser to start
            self.log("🌐 Browser started in virtual display")
            
        except Exception as e:
            self.log(f"⚠️ Could not start browser in virtual display: {str(e)}")
    
    def get_screen_size(self) -> Tuple[int, int]:
        return (self.width, self.height)
    
    def take_screenshot(self) -> str:
        try:
            # Use xwd to capture virtual display
            result = subprocess.run([
                'xwd', '-root', '-display', self.display_env
            ], capture_output=True)
            
            if result.returncode != 0:
                raise Exception("xwd failed")
            
            # Convert xwd to PNG using ImageMagick
            convert_result = subprocess.run([
                'convert', 'xwd:-', 'png:-'
            ], input=result.stdout, capture_output=True)
            
            if convert_result.returncode != 0:
                raise Exception("convert failed")
            
            # Encode to base64
            screenshot_b64 = base64.b64encode(convert_result.stdout).decode()
            return screenshot_b64
            
        except Exception as e:
            self.log(f"❌ Virtual screenshot failed: {str(e)}")
            return ""
    
    def click(self, x: int, y: int, button: str = "left") -> bool:
        try:
            button_num = "1" if button == "left" else "3"
            subprocess.run([
                'xdotool', 'mousemove', '--display', self.display_env,
                str(x), str(y)
            ], check=True)
            subprocess.run([
                'xdotool', 'click', '--display', self.display_env, button_num
            ], check=True)
            return True
        except Exception as e:
            self.log(f"❌ Virtual click failed: {str(e)}")
            return False
    
    def double_click(self, x: int, y: int) -> bool:
        try:
            subprocess.run([
                'xdotool', 'mousemove', '--display', self.display_env,
                str(x), str(y)
            ], check=True)
            subprocess.run([
                'xdotool', 'click', '--display', self.display_env,
                '--repeat', '2', '--delay', '100', '1'
            ], check=True)
            return True
        except Exception as e:
            self.log(f"❌ Virtual double click failed: {str(e)}")
            return False
    
    def type_text(self, text: str) -> bool:
        try:
            subprocess.run([
                'xdotool', 'type', '--display', self.display_env, text
            ], check=True)
            return True
        except Exception as e:
            self.log(f"❌ Virtual type failed: {str(e)}")
            return False
    
    def press_key(self, key: str) -> bool:
        try:
            # Map common keys
            key_map = {
                'enter': 'Return',
                'tab': 'Tab',
                'space': 'space',
                'escape': 'Escape',
                'cmd+c': 'ctrl+c',
                'cmd+v': 'ctrl+v',
            }
            
            mapped_key = key_map.get(key, key)
            subprocess.run([
                'xdotool', 'key', '--display', self.display_env, mapped_key
            ], check=True)
            return True
        except Exception as e:
            self.log(f"❌ Virtual key press failed: {str(e)}")
            return False
    
    def scroll(self, x: int, y: int, clicks: int) -> bool:
        try:
            button = "4" if clicks > 0 else "5"  # Scroll up/down
            for _ in range(abs(clicks)):
                subprocess.run([
                    'xdotool', 'mousemove', '--display', self.display_env,
                    str(x), str(y)
                ], check=True)
                subprocess.run([
                    'xdotool', 'click', '--display', self.display_env, button
                ], check=True)
            return True
        except Exception as e:
            self.log(f"❌ Virtual scroll failed: {str(e)}")
            return False
    
    def drag(self, start_x: int, start_y: int, end_x: int, end_y: int) -> bool:
        try:
            subprocess.run([
                'xdotool', 'mousemove', '--display', self.display_env,
                str(start_x), str(start_y)
            ], check=True)
            subprocess.run([
                'xdotool', 'mousedown', '--display', self.display_env, '1'
            ], check=True)
            subprocess.run([
                'xdotool', 'mousemove', '--display', self.display_env,
                str(end_x), str(end_y)
            ], check=True)
            subprocess.run([
                'xdotool', 'mouseup', '--display', self.display_env, '1'
            ], check=True)
            return True
        except Exception as e:
            self.log(f"❌ Virtual drag failed: {str(e)}")
            return False
    
    def move_mouse(self, x: int, y: int) -> bool:
        try:
            subprocess.run([
                'xdotool', 'mousemove', '--display', self.display_env,
                str(x), str(y)
            ], check=True)
            return True
        except Exception as e:
            self.log(f"❌ Virtual mouse move failed: {str(e)}")
            return False
    
    def cleanup(self):
        """Clean up virtual display and processes"""
        try:
            if self.browser_process:
                self.browser_process.terminate()
                self.browser_process.wait(timeout=5)
                
            if self.xvfb_process:
                self.xvfb_process.terminate()
                self.xvfb_process.wait(timeout=5)
                
            self.log("🧹 Virtual display cleaned up")
        except Exception as e:
            self.log(f"⚠️ Cleanup warning: {str(e)}")
    
    def __del__(self):
        """Cleanup on destruction"""
        self.cleanup()


class MacOSVirtualDisplayBackend(DisplayBackend):
    """macOS-specific virtual display backend using Docker or alternative methods"""
    
    def __init__(self, log_callback=None, width: int = 1920, height: int = 1080):
        super().__init__(log_callback)
        self.width = width
        self.height = height
        
        self.log("🍎 macOS Virtual Display - Using simulated mode")
        self.log("💡 For true virtual display on macOS, consider:")
        self.log("   1. Install XQuartz: brew install --cask xquartz")
        self.log("   2. Use Docker with VNC")
        self.log("   3. Use a Linux VM")
        
        # For now, we'll create a "virtual" mode that still uses real display
        # but with clear warnings and isolation
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0.1
        
    def get_screen_size(self) -> Tuple[int, int]:
        return (self.width, self.height)
    
    def take_screenshot(self) -> str:
        try:
            # Take screenshot of real display but log it as virtual
            screenshot = pyautogui.screenshot()
            buffer = io.BytesIO()
            screenshot.save(buffer, format='PNG')
            screenshot_b64 = base64.b64encode(buffer.getvalue()).decode()
            self.log("📸 Virtual screenshot captured (using real display)")
            return screenshot_b64
        except Exception as e:
            self.log(f"❌ Screenshot failed: {str(e)}")
            return ""
    
    def click(self, x: int, y: int, button: str = "left") -> bool:
        try:
            self.log(f"🖱️ Virtual click at ({x}, {y}) - WARNING: Using real display")
            if button == "right":
                pyautogui.rightClick(x, y)
            else:
                pyautogui.click(x, y)
            return True
        except Exception as e:
            self.log(f"❌ Click failed: {str(e)}")
            return False
    
    def double_click(self, x: int, y: int) -> bool:
        try:
            self.log(f"🖱️ Virtual double click at ({x}, {y}) - WARNING: Using real display")
            pyautogui.doubleClick(x, y)
            return True
        except Exception as e:
            self.log(f"❌ Double click failed: {str(e)}")
            return False
    
    def type_text(self, text: str) -> bool:
        try:
            self.log(f"⌨️ Virtual type: {text} - WARNING: Using real display")
            pyautogui.write(text)
            return True
        except Exception as e:
            self.log(f"❌ Type failed: {str(e)}")
            return False
    
    def press_key(self, key: str) -> bool:
        try:
            self.log(f"⌨️ Virtual key press: {key} - WARNING: Using real display")
            pyautogui.press(key)
            return True
        except Exception as e:
            self.log(f"❌ Key press failed: {str(e)}")
            return False
    
    def scroll(self, x: int, y: int, clicks: int) -> bool:
        try:
            self.log(f"📜 Virtual scroll at ({x}, {y}) - WARNING: Using real display")
            pyautogui.scroll(clicks, x, y)
            return True
        except Exception as e:
            self.log(f"❌ Scroll failed: {str(e)}")
            return False
    
    def drag(self, start_x: int, start_y: int, end_x: int, end_y: int) -> bool:
        try:
            self.log(f"🖱️ Virtual drag from ({start_x}, {start_y}) to ({end_x}, {end_y}) - WARNING: Using real display")
            pyautogui.drag(end_x - start_x, end_y - start_y, duration=0.5)
            return True
        except Exception as e:
            self.log(f"❌ Drag failed: {str(e)}")
            return False
    
    def move_mouse(self, x: int, y: int) -> bool:
        try:
            pyautogui.moveTo(x, y)
            return True
        except Exception as e:
            self.log(f"❌ Mouse move failed: {str(e)}")
            return False


def create_display_backend(backend_type: str = "real", **kwargs) -> DisplayBackend:
    """Factory function to create display backends"""
    if backend_type == "virtual":
        import platform
        if platform.system() == "Darwin":  # macOS
            try:
                # Try to create full virtual display first
                return VirtualDisplayBackend(**kwargs)
            except Exception as e:
                # Fall back to macOS-specific backend
                print(f"⚠️ Full virtual display failed: {e}")
                print("🔄 Falling back to macOS compatibility mode")
                return MacOSVirtualDisplayBackend(**kwargs)
        else:
            return VirtualDisplayBackend(**kwargs)
    else:
        return RealDisplayBackend(**kwargs)
