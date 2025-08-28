#!/bin/bash

# TestMonkey Quick Run Script

echo "🐒 Starting TestMonkey..."

# Check if virtual environment exists
if [ ! -d "testmonkey-env" ]; then
    echo "❌ Virtual environment not found. Please run ./scripts/setup.sh first"
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found. Please create one:"
    echo "   cp env.example .env"
    echo "   # Then edit .env and add your ANTHROPIC_API_KEY"
    exit 1
fi

# Activate virtual environment
source testmonkey-env/bin/activate

# Run the app
cd src && python app.py
