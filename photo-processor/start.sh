#!/bin/bash

# Drone Photo Processor - Quick Start Script

echo "🚀 Starting Drone Photo Processor..."

# Check if Poetry is installed
if ! command -v poetry &> /dev/null; then
    echo "❌ Poetry is not installed. Installing Poetry..."
    curl -sSL https://install.python-poetry.org | python3 -
    export PATH="$HOME/.local/bin:$PATH"
fi

# Check if dependencies are installed
if [ ! -d ".venv" ]; then
    echo "📦 Installing dependencies with Poetry..."
    poetry install
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from example..."
    cp .env.example .env
fi

# Create uploads directory if it doesn't exist
mkdir -p static/uploads

echo "✅ All dependencies installed!"
echo "🌐 Starting web server on http://localhost:5000"
echo "Press Ctrl+C to stop the server"
echo ""

# Start the application
poetry run python app.py