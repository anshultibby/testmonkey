#!/bin/bash

# Simple DMG creation script for TestMonkey
# Usage: ./create-dmg.sh

set -e

APP_NAME="TestMonkey"
VERSION="1.0.0"
BUILD_DIR="build/Release"
DMG_NAME="${APP_NAME}-${VERSION}.dmg"

echo "🚀 Creating DMG for ${APP_NAME} v${VERSION}..."

# Check if create-dmg is installed
if ! command -v create-dmg &> /dev/null; then
    echo "📦 Installing create-dmg..."
    npm install -g create-dmg
fi

# Check if app exists
if [ ! -d "${BUILD_DIR}/${APP_NAME}.app" ]; then
    echo "❌ Error: ${APP_NAME}.app not found in ${BUILD_DIR}"
    echo "   Please build your app first in Xcode"
    exit 1
fi

# Create DMG
echo "📀 Creating DMG..."
create-dmg \
    --volname "${APP_NAME} Installer" \
    --window-pos 200 120 \
    --window-size 800 400 \
    --icon-size 100 \
    --app-drop-link 600 185 \
    "${DMG_NAME}" \
    "${BUILD_DIR}"

echo "✅ DMG created: ${DMG_NAME}"
echo "🎉 Ready to distribute!"
