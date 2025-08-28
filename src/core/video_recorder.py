"""
Video Recording for TestMonkey
Records screen during test execution
"""

import cv2
import numpy as np
import pyautogui
import threading
import time
import os
from datetime import datetime
from typing import Optional

class VideoRecorder:
    """Records screen during test execution"""
    
    def __init__(self, output_dir: str = "recordings"):
        self.output_dir = output_dir
        self.is_recording = False
        self.video_writer = None
        self.recording_thread = None
        self.current_filename = None
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Get screen dimensions
        self.screen_size = pyautogui.size()
        
    def start_recording(self, test_id: str) -> str:
        """Start recording screen"""
        if self.is_recording:
            self.stop_recording()
            
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.current_filename = f"{test_id}_{timestamp}.mp4"
        filepath = os.path.join(self.output_dir, self.current_filename)
        
        # Setup video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.video_writer = cv2.VideoWriter(
            filepath, 
            fourcc, 
            10.0,  # 10 FPS
            self.screen_size
        )
        
        if not self.video_writer.isOpened():
            raise Exception("Failed to open video writer")
            
        self.is_recording = True
        
        # Start recording thread
        self.recording_thread = threading.Thread(target=self._record_loop)
        self.recording_thread.daemon = True
        self.recording_thread.start()
        
        return filepath
        
    def stop_recording(self) -> Optional[str]:
        """Stop recording and return filename"""
        if not self.is_recording:
            return None
            
        self.is_recording = False
        
        # Wait for recording thread to finish
        if self.recording_thread:
            self.recording_thread.join(timeout=5)
            
        # Close video writer
        if self.video_writer:
            self.video_writer.release()
            self.video_writer = None
            
        filename = self.current_filename
        self.current_filename = None
        
        return filename
        
    def _record_loop(self):
        """Main recording loop"""
        while self.is_recording:
            try:
                # Take screenshot
                screenshot = pyautogui.screenshot()
                
                # Convert PIL to OpenCV format
                frame = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
                
                # Write frame
                if self.video_writer:
                    self.video_writer.write(frame)
                    
                # Wait for next frame (10 FPS = 0.1 seconds)
                time.sleep(0.1)
                
            except Exception as e:
                print(f"Recording error: {e}")
                break
                
    def get_recording_path(self, filename: str) -> str:
        """Get full path to recording file"""
        return os.path.join(self.output_dir, filename)
        
    def list_recordings(self) -> list:
        """List all recording files"""
        if not os.path.exists(self.output_dir):
            return []
            
        recordings = []
        for filename in os.listdir(self.output_dir):
            if filename.endswith('.mp4'):
                filepath = os.path.join(self.output_dir, filename)
                stat = os.stat(filepath)
                recordings.append({
                    'filename': filename,
                    'size': stat.st_size,
                    'created': datetime.fromtimestamp(stat.st_ctime),
                    'modified': datetime.fromtimestamp(stat.st_mtime)
                })
                
        # Sort by creation time (newest first)
        recordings.sort(key=lambda x: x['created'], reverse=True)
        return recordings
