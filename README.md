# 🐒 TestMonkey

**Natural Language Browser Testing with Claude's Computer Use Agent**

A Mac app that lets you test websites by describing what you want to test in plain English.

## Quick Start

```bash
# 1. Setup
./scripts/setup.sh

# 2. Add your API key
cp env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# 3. Run
./run.sh

# 4. Open http://localhost:5000 in your browser
```

## Documentation

- **[Full README](docs/README.md)** - Complete setup and usage guide
- **[Architecture](docs/ARCHITECTURE.md)** - Technical architecture and cross-platform plans  
- **[MVP Plan](docs/MVP_PLAN.md)** - Product roadmap and feature planning

## Project Structure

```
testmonkey/
├── src/                    # Main application code
│   ├── app.py             # Flask web application
│   ├── core/              # Business logic
│   └── web/               # Web interface (templates, static files)
├── docs/                  # Documentation
├── scripts/               # Build and setup scripts
├── tests/                 # Unit tests (future)
├── .env.example          # Environment template
└── requirements.txt      # Python dependencies
```

## What It Does

1. **You describe** a test in plain English
2. **Claude sees** the browser screen and performs actions
3. **You get** step-by-step results with explanations

**Example**: "Go to google.com and search for 'TestMonkey'" → Claude automatically navigates, finds the search box, types, and searches.

---

**Built with ❤️ for QA engineers who hate repetitive clicking**
