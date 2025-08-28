#!/bin/bash

# Install TestMonkey Direct Claude Dependencies

echo "🐒 Installing TestMonkey dependencies..."

# Activate virtual environment
source testmonkey-env/bin/activate

# Install Python dependencies using the venv pip directly
echo "📦 Installing Python packages..."
testmonkey-env/bin/pip install -r requirements.txt

echo ""
echo "✅ Dependencies installed!"
echo ""
echo "⚠️  IMPORTANT: You need to grant permissions to TestMonkey:"
echo "   1. Go to System Preferences → Privacy & Security"
echo "   2. Enable 'Screen Recording' for Terminal (or your IDE)"
echo "   3. Enable 'Accessibility' for Terminal (or your IDE)"
echo ""
echo "🚀 Ready to run TestMonkey!"
