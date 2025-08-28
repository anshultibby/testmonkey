#!/bin/bash

# TestMonkey MVP Setup Script

echo "🐒 Setting up TestMonkey MVP..."

# Check if Python 3.8+ is installed
python3 --version >/dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv testmonkey-env

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source testmonkey-env/bin/activate

# Install dependencies
echo "⬇️  Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 To run TestMonkey:"
echo "   1. Create .env file with your API key:"
echo "      cp env.example .env"
echo "      # Then edit .env and add your actual API key"
echo ""
echo "   2. Activate the virtual environment:"
echo "      source testmonkey-env/bin/activate"
echo ""
echo "   3. Run the web app:"
echo "      cd src && python app.py"
echo ""
echo "   4. Open http://localhost:5000 in your browser"
echo ""
echo "💡 Get your API key from: https://console.anthropic.com/"
