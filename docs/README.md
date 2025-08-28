# 🐒 TestMonkey MVP

**Natural Language Browser Testing with Claude's Computer Use Agent**

A super lean Mac app that lets you test websites by describing what you want to test in plain English. Powered by Stagehand + Claude's computer use capabilities.

## Quick Start

### 1. Setup
```bash
# Clone/download this repo, then:
./scripts/setup.sh
```

### 2. Setup API Key
1. Go to [https://console.anthropic.com/](https://console.anthropic.com/)
2. Create an account and get your API key
3. Create `.env` file:
```bash
cp env.example .env
# Edit .env and add your actual API key
```

### 3. Run TestMonkey
```bash
# Quick way:
./run.sh

# Or manually:
source testmonkey-env/bin/activate
cd src && python app.py
```

### 4. Open in Browser
Go to http://localhost:5000

## How to Use

### Example Tests You Can Run:

**Basic Navigation:**
```
Go to google.com and search for 'TestMonkey'
```

**Login Testing:**
```
Test login on github.com with wrong password
```

**Generic Testing:**
```
Go to example.com and click all the navigation links
```

**Form Testing:**
```
Fill out the contact form on example.com with test data
```

## What It Does

1. **You type** a test description in plain English
2. **Claude sees** the browser screen (via Stagehand)
3. **Claude performs** the actions (clicking, typing, navigating)
4. **You get** step-by-step results with explanations

## Architecture

```
[Your Description] → [TestMonkey App] → [Stagehand] → [Claude Computer Use] → [Browser]
```

- **TestMonkey**: Simple Python/Tkinter GUI
- **Stagehand**: Browser automation framework
- **Claude**: AI agent that can "see" and control the browser
- **Browser**: Automated Chrome/Chromium instance

## Why This is Cool

### vs Traditional Testing Tools:
- ✅ **No code** - just describe what you want to test
- ✅ **Self-healing** - adapts to UI changes automatically  
- ✅ **Works anywhere** - any website, any UI
- ✅ **Human-like** - sees the page like you do

### vs Manual Testing:
- ✅ **10x faster** - no human clicking required
- ✅ **Consistent** - same test every time
- ✅ **Documented** - automatic step-by-step logs

## Limitations (MVP)

- Mac only (for now)
- Requires Anthropic API key (costs ~$0.01-0.10 per test)
- Simple UI (no test suites, scheduling, etc.)
- Basic error handling

## Future Plans

- **Cross-platform** (Windows, Linux)
- **Advanced features** (test suites, CI/CD integration)
- **Better UI** (Electron app with rich interface)
- **Team features** (sharing tests, collaboration)

## Troubleshooting

### "Stagehand not found"
```bash
pip install stagehand-py
```

### "ANTHROPIC_API_KEY not found"
```bash
# Create .env file with your API key
cp env.example .env
# Edit .env and add: ANTHROPIC_API_KEY=your-key-here
```

### "Permission denied" on setup
```bash
chmod +x setup.sh
```

## Contributing

This is a lean MVP! Ideas for improvements:
- Better natural language parsing
- More test scenario templates
- Screenshot comparison features
- Integration with bug tracking tools

---

**Built with ❤️ for QA engineers who hate repetitive clicking**
