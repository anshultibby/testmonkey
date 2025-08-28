#!/bin/bash

echo "🎨 Starting TestMonkey Next.js Frontend..."

cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing Node.js dependencies..."
    npm install
fi

# Start Next.js development server
echo "🌟 Starting Next.js server on http://localhost:3000"
npm run dev
