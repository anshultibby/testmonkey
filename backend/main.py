#!/usr/bin/env python3
"""
TestMonkey FastAPI Backend
Modern async API server with WebSocket support
"""

import asyncio
import json
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

# Import TestMonkey core modules
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.claude_computer_use import ClaudeComputerUse
from core.agent_factory import AgentFactory, AgentType
from core.test_history import TestHistory


# Pydantic Models
class TestRequest(BaseModel):
    test_description: str = Field(..., min_length=1, description="Description of the test to run")
    display_mode: str = Field(default="real", description="Display mode: 'real' or 'virtual'")
    display_width: int = Field(default=1920, ge=800, le=3840, description="Virtual display width")
    display_height: int = Field(default=1080, ge=600, le=2160, description="Virtual display height")
    timeout: int = Field(default=300, ge=30, le=1800, description="Test timeout in seconds")


class TestResponse(BaseModel):
    test_id: str
    message: str
    status: str


class LogEntry(BaseModel):
    timestamp: str
    message: str
    level: str = "info"


class TestStatus(BaseModel):
    test_id: Optional[str]
    status: str  # idle, running, completed, failed
    logs: List[LogEntry]
    start_time: Optional[str]
    end_time: Optional[str]


# Global state management
class TestManager:
    def __init__(self):
        self.current_test: Optional[ClaudeComputerUse] = None
        self.test_status = TestStatus(
            test_id=None,
            status="idle",
            logs=[],
            start_time=None,
            end_time=None
        )
        self.websocket_connections: List[WebSocket] = []
        self.test_history = TestHistory()
    
    async def start_test(self, request: TestRequest) -> TestResponse:
        """Start a new test"""
        if self.test_status.status == "running":
            raise HTTPException(status_code=400, detail="Test already running")
        
        # Generate test ID
        test_id = str(uuid.uuid4())[:8]
        
        # Reset status
        self.test_status = TestStatus(
            test_id=test_id,
            status="running",
            logs=[],
            start_time=datetime.now().isoformat(),
            end_time=None
        )
        
        # Create Claude computer use instance
        self.current_test = ClaudeComputerUse(
            log_callback=self._log_callback,
            display_mode=request.display_mode,
            width=request.display_width,
            height=request.display_height
        )
        
        # Start test in background
        asyncio.create_task(self._run_test_async(request))
        
        # Broadcast status update
        await self._broadcast_status()
        
        return TestResponse(
            test_id=test_id,
            message=f"Test started in {request.display_mode} mode",
            status="running"
        )
    
    async def stop_test(self) -> Dict[str, str]:
        """Stop the current test"""
        if self.test_status.status != "running":
            raise HTTPException(status_code=400, detail="No test running")
        
        self.test_status.status = "stopped"
        self.test_status.end_time = datetime.now().isoformat()
        
        self._log_callback("🛑 Test stopped by user")
        await self._broadcast_status()
        
        return {"message": "Test stopped"}
    
    async def _run_test_async(self, request: TestRequest):
        """Run test asynchronously"""
        try:
            # Open browser if using real display
            if request.display_mode == "real":
                self.current_test.open_browser()
            
            # Run the test
            success = await self.current_test.run_test(request.test_description)
            
            # Update status
            self.test_status.status = "completed" if success else "failed"
            self.test_status.end_time = datetime.now().isoformat()
            
            self._log_callback(f"✅ Test {'completed successfully' if success else 'failed'}")
            
        except Exception as e:
            self.test_status.status = "failed"
            self.test_status.end_time = datetime.now().isoformat()
            self._log_callback(f"❌ Test failed: {str(e)}")
        
        finally:
            await self._broadcast_status()
    
    def _log_callback(self, message: str):
        """Handle log messages from test execution"""
        log_entry = LogEntry(
            timestamp=datetime.now().isoformat(),
            message=message,
            level="info"
        )
        
        self.test_status.logs.append(log_entry)
        
        # Broadcast to WebSocket clients
        asyncio.create_task(self._broadcast_log(log_entry))
    
    async def _broadcast_status(self):
        """Broadcast status update to all WebSocket clients"""
        if not self.websocket_connections:
            return
        
        message = {
            "type": "status_update",
            "data": self.test_status.dict()
        }
        
        # Send to all connected clients
        disconnected = []
        for websocket in self.websocket_connections:
            try:
                await websocket.send_text(json.dumps(message))
            except:
                disconnected.append(websocket)
        
        # Remove disconnected clients
        for ws in disconnected:
            self.websocket_connections.remove(ws)
    
    async def _broadcast_log(self, log_entry: LogEntry):
        """Broadcast new log entry to all WebSocket clients"""
        if not self.websocket_connections:
            return
        
        message = {
            "type": "log_entry",
            "data": log_entry.dict()
        }
        
        # Send to all connected clients
        disconnected = []
        for websocket in self.websocket_connections:
            try:
                await websocket.send_text(json.dumps(message))
            except:
                disconnected.append(websocket)
        
        # Remove disconnected clients
        for ws in disconnected:
            self.websocket_connections.remove(ws)
    
    def add_websocket(self, websocket: WebSocket):
        """Add WebSocket connection"""
        self.websocket_connections.append(websocket)
    
    def remove_websocket(self, websocket: WebSocket):
        """Remove WebSocket connection"""
        if websocket in self.websocket_connections:
            self.websocket_connections.remove(websocket)


# Global test manager
test_manager = TestManager()


# Lifespan management
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 TestMonkey FastAPI backend starting...")
    yield
    # Shutdown
    print("🛑 TestMonkey FastAPI backend shutting down...")


# Create FastAPI app
app = FastAPI(
    title="TestMonkey API",
    description="Natural Language Browser Testing with Claude",
    version="2.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3333", "http://localhost:8888"],  # Next.js and FastAPI
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# API Routes
@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "TestMonkey FastAPI Backend",
        "version": "2.0.0",
        "status": "running"
    }


@app.get("/api/status")
async def get_status():
    """Get current test status"""
    return test_manager.test_status


@app.post("/api/test/start", response_model=TestResponse)
async def start_test(request: TestRequest):
    """Start a new test"""
    return await test_manager.start_test(request)


@app.post("/api/test/stop")
async def stop_test():
    """Stop the current test"""
    return await test_manager.stop_test()


@app.get("/api/test/history")
async def get_test_history():
    """Get test history"""
    tests = test_manager.test_history.get_all_tests(limit=50)
    return {"tests": tests}


@app.get("/api/test/stats")
async def get_test_stats():
    """Get test statistics"""
    stats = test_manager.test_history.get_stats()
    return stats


# WebSocket endpoint for real-time updates
@app.websocket("/ws/test-updates")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time test updates"""
    await websocket.accept()
    test_manager.add_websocket(websocket)
    
    try:
        # Send current status immediately
        await websocket.send_text(json.dumps({
            "type": "status_update",
            "data": test_manager.test_status.dict()
        }))
        
        # Keep connection alive
        while True:
            # Wait for messages (ping/pong)
            try:
                data = await websocket.receive_text()
                # Echo back for ping/pong
                await websocket.send_text(json.dumps({"type": "pong", "data": data}))
            except WebSocketDisconnect:
                break
                
    except WebSocketDisconnect:
        pass
    finally:
        test_manager.remove_websocket(websocket)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8888,  # Non-standard port to avoid conflicts
        reload=True,
        log_level="info"
    )
