# 🐒 TestMonkey Direct - Claude Computer Use

**Simple, powerful browser testing using Claude's computer use capabilities directly**

## What This Does

TestMonkey Direct uses Claude's computer use API to:
1. **See your screen** (takes screenshots)
2. **Control your mouse and keyboard** (clicks, types, scrolls)
3. **Open browsers** and navigate websites
4. **Follow natural language instructions** to test websites

## Quick Setup

### 1. Install Dependencies
```bash
./install_deps.sh
```

### 2. Grant Permissions (REQUIRED)
Go to **System Preferences → Privacy & Security**:
- ✅ Enable **Screen Recording** for Terminal (or your IDE)
- ✅ Enable **Accessibility** for Terminal (or your IDE)

### 3. Add API Key
```bash
cp env.example .env
# Edit .env and add: ANTHROPIC_API_KEY=your-key-here
```

### 4. Run
```bash
./run.sh
# Open http://localhost:5000
```

## How It Works

### Simple Architecture:
```
[You] → [TestMonkey] → [Claude Computer Use API] → [Your Mac Screen]
                                ↓
                        [Mouse/Keyboard Actions]
```

### Example Flow:
1. **You say**: "Go to google.com and search for cats"
2. **TestMonkey**: Takes screenshot, sends to Claude
3. **Claude**: "I see the desktop. I'll open a browser"
4. **TestMonkey**: Opens browser
5. **Claude**: "I see Google. I'll click the search box"
6. **TestMonkey**: Clicks at coordinates Claude specified
7. **Claude**: "I'll type 'cats'"
8. **TestMonkey**: Types "cats"
9. **Claude**: "I'll press Enter"
10. **TestMonkey**: Presses Enter
11. **Result**: Search completed!

## Key Benefits

### ✅ **No Browser-Specific Code**
- Works with any browser (Safari, Chrome, Firefox)
- No selectors, no DOM manipulation
- Just sees and clicks like a human

### ✅ **Handles Any Website**
- Dynamic content, SPAs, complex UIs
- Popups, modals, loading states
- Adapts to UI changes automatically

### ✅ **Natural Language**
- "Click the blue button on the right"
- "Fill out the form with test data"
- "Verify the error message appears"

### ✅ **Visual Understanding**
- Claude can see images, buttons, text
- Understands layout and context
- Makes intelligent decisions

## Example Tests

### Basic Navigation
```
"Go to apple.com and click on iPhone"
```

### Form Testing
```
"Go to the contact page and fill out the form with fake data"
```

### Login Testing
```
"Try to login with wrong credentials and verify error message"
```

### E-commerce Testing
```
"Add a product to cart and go to checkout"
```

## Technical Details

### Dependencies
- **anthropic** - Claude API client
- **pyautogui** - Mouse/keyboard control
- **pillow** - Screenshot handling
- **flask** - Web interface

### Permissions Required
- **Screen Recording** - To take screenshots for Claude
- **Accessibility** - To control mouse/keyboard

### Cost
- ~$0.01-0.10 per test (depends on complexity)
- Screenshots are sent to Claude API

## Limitations

- **macOS only** (for now)
- **Requires permissions** (security feature)
- **Internet required** (Claude API)
- **Not instant** (~2-3 seconds per action)

## Why This Approach is Powerful

### vs Traditional Tools (Selenium, Playwright):
- ✅ **No coding** - just describe what to test
- ✅ **Self-healing** - adapts to UI changes
- ✅ **Works everywhere** - any website, any browser
- ✅ **Human-like** - sees and acts like a person

### vs Stagehand/Other Tools:
- ✅ **Direct control** - no abstraction layers
- ✅ **Full power** - access to all Claude capabilities
- ✅ **Simpler** - fewer dependencies
- ✅ **More reliable** - direct API communication

---

**This is the future of browser testing - AI that sees and acts like a human! 🚀**
