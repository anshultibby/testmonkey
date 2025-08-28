# 🖥️ Virtual Display Setup Guide

TestMonkey now supports virtual display mode to run tests in the background while you use your computer normally!

## 🍎 macOS Setup

### Option 1: XQuartz (Recommended)
```bash
# Install XQuartz (provides X11 for macOS)
brew install --cask xquartz

# Install additional tools
brew install xdotool imagemagick

# Restart your terminal after installation
# Then test virtual display mode
```

### Option 2: Docker with VNC (Advanced)
```bash
# Use a Docker container with virtual desktop
docker run -d -p 5900:5900 -p 6080:6080 \
  --name testmonkey-virtual \
  dorowu/ubuntu-desktop-lxde-vnc

# Access via VNC: localhost:5900
# Or web browser: http://localhost:6080
```

### Option 3: Compatibility Mode (Fallback)
If XQuartz isn't available, TestMonkey will automatically fall back to compatibility mode:
- Still uses your real display
- But provides clear warnings
- Allows testing the virtual display API

## 🐧 Linux Setup
```bash
# Ubuntu/Debian
sudo apt-get install xvfb xdotool imagemagick firefox

# CentOS/RHEL
sudo yum install xorg-x11-server-Xvfb xdotool ImageMagick firefox
```

## 🚀 Usage

### Python API
```python
from core.agent_factory import AgentFactory, AgentType

# Real display (current behavior)
agent = AgentFactory.create_agent(
    AgentType.COMPUTER_USE,
    display_mode="real"
)

# Virtual display (background mode)
agent = AgentFactory.create_agent(
    AgentType.COMPUTER_USE,
    display_mode="virtual",
    width=1920,
    height=1080
)
```

### Web UI
```javascript
// Send request with display mode
fetch('/run_test', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        test_description: "Navigate to Google and search for 'TestMonkey'",
        display_mode: "virtual",  // or "real"
        display_width: 1920,
        display_height: 1080
    })
});
```

## 🔧 Troubleshooting

### macOS Issues
- **"No available formula with the name 'xvfb'"**: Use `brew install --cask xquartz` instead
- **"xdotool not found"**: Install with `brew install xdotool`
- **Permission denied**: Make sure XQuartz is properly installed and terminal is restarted

### Linux Issues
- **"Xvfb command not found"**: Install with package manager (see Linux setup above)
- **Display not starting**: Check if port :99 is already in use
- **Screenshot fails**: Make sure ImageMagick is installed

### General Issues
- **Virtual mode not working**: System will automatically fall back to real display mode
- **Dependencies missing**: Check installation commands for your OS above

## 🎯 Benefits

✅ **Background Testing**: Run tests while using your computer normally  
✅ **Isolated Environment**: Clean virtual desktop for each test  
✅ **Same Functionality**: All TestMonkey features work in virtual mode  
✅ **Easy Switching**: Just change the `display_mode` parameter  
✅ **Automatic Fallback**: Gracefully handles missing dependencies  

## 📝 Notes

- Virtual display creates an isolated X11 session
- Screenshots and interactions happen in virtual space only
- Firefox automatically starts in the virtual display
- Video recording works with virtual displays
- All conversation history and message storage features remain the same
