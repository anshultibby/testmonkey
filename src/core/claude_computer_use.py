"""
Direct Claude Computer Use Integration
Simple, powerful interface to Claude's computer use capabilities
"""

from datetime import datetime
from typing import List, Dict, Any, Callable, Optional

from .video_recorder import VideoRecorder
from .test_history import TestHistory
from .agent_factory import AgentFactory, AgentType



class ClaudeComputerUse:
    """Direct interface to Claude's computer use capabilities"""
    
    def __init__(self, log_callback: Callable[[str], None] = None, display_mode: str = "real", **display_kwargs):
        self.log_callback = log_callback or print
        self.display_mode = display_mode
        
        # Initialize components
        self.video_recorder = VideoRecorder()
        self.test_history = TestHistory()
        
        # Create computer use agent with display mode
        self.agent = AgentFactory.create_agent(
            AgentType.COMPUTER_USE,
            log_callback=self.log_callback,
            display_mode=display_mode,
            **display_kwargs
        )
        
        # Current test tracking
        self.current_test_id = None
        self.test_start_time = None
        self.test_logs = []
        self.screenshots = []
        
    def log(self, message: str):
        """Log a message with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.log_callback(log_entry)
        
        # Store log for test history
        if self.current_test_id:
            self.test_logs.append(log_entry)
        
    def open_browser(self, url: str = "https://google.com"):
        """Open browser to a specific URL - delegated to agent"""
        self.agent.computer_tools.open_browser(url)
            
    async def run_test(self, test_description: str) -> bool:
        """Run a test using the clean Claude agent loop"""
        # Create test record
        self.current_test_id = self.test_history.create_test(test_description)
        self.test_start_time = datetime.now()
        self.test_logs = []
        self.screenshots = []
        
        # Start video recording
        video_path = None
        try:
            video_path = self.video_recorder.start_recording(self.current_test_id)
            self.log(f"📹 Recording started: {video_path}")
        except Exception as e:
            self.log(f"⚠️ Video recording failed: {e}")
            
        try:
            # Use the new agent system
            success = await self.agent.run_browser_test(test_description)
            
            if success:
                self._finish_test(True)
            else:
                self._finish_test(False, "Test execution failed")
                
            return success
            
        except Exception as e:
            self.log(f"❌ Test failed: {str(e)}")
            self._finish_test(False, str(e))
            return False
            
    def _finish_test(self, success: bool, error_message: str = None):
        """Finish test and save results"""
        try:
            # Stop video recording
            video_filename = self.video_recorder.stop_recording()
            if video_filename:
                self.log(f"📹 Recording saved: {video_filename}")
                
            # Calculate duration
            duration = None
            if self.test_start_time:
                duration = (datetime.now() - self.test_start_time).total_seconds()
                
            # Update test record
            self.test_history.update_test(
                self.current_test_id,
                status='completed' if success else 'failed',
                end_time=datetime.now(),
                duration_seconds=duration,
                video_filename=video_filename,
                logs=self.test_logs,
                screenshots=self.screenshots,
                error_message=error_message
            )
            
            self.log(f"💾 Test saved with ID: {self.current_test_id}")
            
        except Exception as e:
            self.log(f"❌ Failed to save test results: {e}")
            
        finally:
            # Reset current test
            self.current_test_id = None
            self.test_start_time = None
            self.test_logs = []
            self.screenshots = []
            
    def get_test_history(self) -> List[Dict[str, Any]]:
        """Get test history"""
        return self.test_history.get_all_tests()
        
    def get_test_stats(self) -> Dict[str, Any]:
        """Get test statistics"""
        return self.test_history.get_stats()
        
    def get_test_details(self, test_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed test information"""
        return self.test_history.get_test(test_id)
