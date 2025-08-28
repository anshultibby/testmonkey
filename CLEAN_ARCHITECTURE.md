# 🏗️ TestMonkey Clean Architecture

## Overview

We've refactored TestMonkey into clean, focused classes following single responsibility principle. Each class has a specific purpose and is easy to understand and maintain.

## Architecture Components

### 1. **ComputerTools** (`src/core/computer_tools.py`)
**Purpose**: Handles all computer use tool actions
- Screenshot capture
- Mouse actions (click, drag, move)
- Keyboard input (type, key press)
- Scrolling and waiting
- Browser opening

**Key Features**:
- Clean action execution with result reporting
- Error handling and logging
- PyAutoGUI integration
- Base64 screenshot encoding

### 2. **ClaudeAgent** (`src/core/claude_agent.py`)
**Purpose**: Manages Claude conversation and tool orchestration
- Claude API communication
- Agent loop with iteration limits
- Tool result formatting
- Conversation flow management

**Key Features**:
- Uses latest Claude model (claude-3-5-sonnet-20241022)
- Proper beta flag handling
- Tool result formatting for Claude
- Clean conversation management

### 3. **ClaudeComputerUse** (`src/core/claude_computer_use.py`)
**Purpose**: High-level test orchestration and history management
- Test lifecycle management
- Video recording coordination
- Test history storage
- Result aggregation

**Key Features**:
- Integrates all components
- Manages test state
- Video recording during tests
- Database storage of results

### 4. **VideoRecorder** (`src/core/video_recorder.py`)
**Purpose**: Screen recording during tests
- OpenCV-based recording
- MP4 output format
- Threading for performance

### 5. **TestHistory** (`src/core/test_history.py`)
**Purpose**: SQLite database management
- Test metadata storage
- Statistics calculation
- History retrieval

## Benefits of This Architecture

### ✅ **Single Responsibility**
Each class has one clear purpose:
- `ComputerTools` → Execute computer actions
- `ClaudeAgent` → Handle Claude conversation
- `ClaudeComputerUse` → Orchestrate tests
- `VideoRecorder` → Record screen
- `TestHistory` → Manage data

### ✅ **Easy to Test**
- Small, focused classes are easy to unit test
- Clear interfaces between components
- Mockable dependencies

### ✅ **Easy to Extend**
- Want new computer actions? Add to `ComputerTools`
- Want different AI models? Modify `ClaudeAgent`
- Want new storage? Replace `TestHistory`

### ✅ **Easy to Debug**
- Clear separation of concerns
- Focused logging in each component
- Isolated error handling

### ✅ **Clean Dependencies**
```
ClaudeComputerUse
├── VideoRecorder
├── TestHistory  
└── ClaudeAgent
    └── ComputerTools
```

## Usage Examples

### Direct Tool Usage
```python
from core.computer_tools import ComputerTools

tools = ComputerTools()
result = tools.execute_action("screenshot")
tools.execute_action("left_click", coordinate=[100, 200])
```

### Agent Conversation
```python
from core.claude_agent import ClaudeAgent

agent = ClaudeAgent()
success, messages = await agent.run_conversation("Take a screenshot")
```

### Full Test Execution
```python
from core.claude_computer_use import ClaudeComputerUse

tester = ClaudeComputerUse()
success = await tester.run_test("Go to google.com and search for cats")
```

## File Structure
```
src/core/
├── computer_tools.py      # Computer action execution
├── claude_agent.py        # Claude conversation management  
├── claude_computer_use.py # Test orchestration
├── video_recorder.py      # Screen recording
└── test_history.py        # Database management
```

## Migration Benefits

### Before (Single Large Class)
- 373 lines in one file
- Mixed responsibilities
- Hard to test individual components
- Difficult to modify specific functionality

### After (Clean Separation)
- `ComputerTools`: 140 lines - focused on actions
- `ClaudeAgent`: 180 lines - focused on conversation
- `ClaudeComputerUse`: 80 lines - focused on orchestration
- Easy to understand and modify each component

## Future Enhancements Made Easy

### Want to Add New Computer Actions?
→ Just modify `ComputerTools.execute_action()`

### Want to Use Claude 4?
→ Just update `ClaudeAgent.model` and `beta_flag`

### Want Different Video Formats?
→ Just modify `VideoRecorder` class

### Want Cloud Storage?
→ Just replace `TestHistory` with cloud implementation

This architecture makes TestMonkey maintainable, testable, and extensible! 🚀
