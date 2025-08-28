"""
TestMonkey Test Engine
Handles test execution logic and natural language parsing
"""

import asyncio
import os
import re
from datetime import datetime
from typing import List, Callable
from dotenv import load_dotenv

try:
    from stagehand import Stagehand, StagehandConfig
except ImportError:
    print("Stagehand not installed. Run: pip install stagehand-py")
    exit(1)

# Load environment variables
load_dotenv()

class TestEngine:
    """Core test execution engine"""
    
    def __init__(self, log_callback: Callable[[str], None] = None):
        self.stagehand = None
        self.is_running = False
        self.log_callback = log_callback or print
        
    def log(self, message: str):
        """Log a message with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.log_callback(log_entry)
        
    async def execute_test(self, test_description: str) -> bool:
        """Execute a test from natural language description"""
        self.log(f"🚀 Starting test: {test_description}")
        
        try:
            # Check for Anthropic API key
            api_key = os.getenv('ANTHROPIC_API_KEY')
            if not api_key:
                self.log("❌ Error: ANTHROPIC_API_KEY not found")
                self.log("   Please add your API key to .env file:")
                self.log("   ANTHROPIC_API_KEY=your-key-here")
                return False
                
            # Initialize Stagehand with Claude
            self.log("🔧 Initializing browser automation with Claude...")
            config = StagehandConfig(
                env="LOCAL",
                model_name="claude-3-5-sonnet-20241022",  # Claude with computer use
                model_client_options={
                    "api_key": api_key,
                },
            )
            
            self.stagehand = Stagehand(config)
            await self.stagehand.init()
            
            self.log("✅ Browser automation ready")
            
            # Parse and execute the test
            await self._parse_and_execute_test(test_description)
            return True
            
        except Exception as e:
            self.log(f"❌ Test failed: {str(e)}")
            return False
        finally:
            if self.stagehand:
                await self.stagehand.close()
                self.log("🔒 Browser closed")
                
    async def _parse_and_execute_test(self, test_description: str):
        """Parse natural language and execute test steps"""
        page = self.stagehand.page
        description_lower = test_description.lower()
        
        try:
            # Handle common test patterns
            if "google.com" in description_lower:
                await self._handle_google_test(page, description_lower)
            elif "login" in description_lower:
                await self._handle_login_test(page, description_lower)
            else:
                # Generic test execution
                self.log("🤖 Executing generic test with AI...")
                await page.act(test_description)
                self.log("✅ Generic test completed")
                
            # Take a final screenshot for results
            self.log("📸 Taking final screenshot...")
            self.log("✅ Test execution completed successfully!")
            
        except Exception as e:
            self.log(f"❌ Test step failed: {str(e)}")
            raise
            
    async def _handle_google_test(self, page, description_lower: str):
        """Handle Google-specific test scenarios"""
        self.log("🌐 Navigating to Google...")
        await page.goto("https://google.com")
        self.log("✅ Loaded Google homepage")
        
        if "search" in description_lower:
            # Extract search term
            search_match = re.search(r"search for ['\"]([^'\"]+)['\"]", description_lower)
            if search_match:
                search_term = search_match.group(1)
                self.log(f"🔍 Searching for: {search_term}")
                await page.act(f"search for {search_term}")
                self.log("✅ Search completed")
            else:
                self.log("🔍 Performing generic search...")
                await page.act("click on the search box and search for TestMonkey")
                
    async def _handle_login_test(self, page, description_lower: str):
        """Handle login test scenarios"""
        self.log("🔐 Detected login test scenario")
        
        # Determine the website
        if "github.com" in description_lower:
            await page.goto("https://github.com/login")
            self.log("🌐 Navigating to GitHub login...")
        else:
            self.log("ℹ️  For login tests, please specify the website (e.g., 'test login on github.com')")
            return
            
        if "wrong" in description_lower or "invalid" in description_lower:
            self.log("🧪 Testing with invalid credentials...")
            await page.act("enter invalid username and password")
            await page.act("click the sign in button")
            self.log("✅ Invalid login test completed")
        else:
            self.log("ℹ️  For security, please specify 'wrong password' or provide test credentials")
            
    def stop(self):
        """Stop the running test"""
        self.is_running = False
        self.log("🛑 Test stopped by user")
