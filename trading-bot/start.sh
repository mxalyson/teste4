#!/bin/bash

echo "=========================================="
echo "   Bybit Trading Bot - Starting...       "
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if config file exists
if [ ! -f "config/config.json" ]; then
    echo ""
    echo "⚠️  Warning: config.json not found"
    echo "Creating config.json from example..."
    
    if [ -f "config/config.example.json" ]; then
        cp config/config.example.json config/config.json
        echo "✅ config.json created"
        echo ""
        echo "⚠️  IMPORTANT: Edit config/config.json with your API keys before running!"
        echo "Press Enter to continue or Ctrl+C to exit and configure first..."
        read
    else
        echo "❌ Error: config.example.json not found"
        exit 1
    fi
fi

echo "✅ Configuration file found"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo ""
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "📚 Installing/Updating dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

if [ $? -ne 0 ]; then
    echo "❌ Error installing dependencies"
    exit 1
fi

echo "✅ Dependencies installed"

# Run the bot
echo ""
echo "=========================================="
echo "   🚀 Starting Trading Bot...            "
echo "=========================================="
echo ""
echo "Press Ctrl+C to stop the bot"
echo ""

python src/runner.py

# Deactivate virtual environment on exit
deactivate