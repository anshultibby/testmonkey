#!/bin/bash

echo "🚀 Starting TestMonkey FastAPI Backend..."

# Check if virtual environment exists
if [ ! -d "backend-env" ]; then
    echo "📦 Creating Python virtual environment..."
    python3 -m venv backend-env
fi

# Activate virtual environment
source backend-env/bin/activate

# Install dependencies
echo "📦 Installing Python dependencies..."
pip install -r backend/requirements.txt

# Start FastAPI server
echo "🌟 Starting FastAPI server on http://localhost:8000"
cd backend && python main.py
