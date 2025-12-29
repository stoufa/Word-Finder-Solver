#!/bin/bash
# Word Finder Tools - Startup Script

echo "🚀 Starting Word Finder Tools Web Application..."
echo ""

# Check if Python3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed. Please install Python 3.7 or higher."
    exit 1
fi

# Check if Flask is installed
if ! python3 -c "import flask" 2>/dev/null; then
    echo "📦 Flask is not installed. Installing now..."
    pip install flask --user
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install Flask. Please run: pip install flask"
        exit 1
    fi
fi

# Check if words.txt exists
if [ ! -f "words.txt" ]; then
    echo "⚠️  Warning: words.txt not found in current directory"
    echo "Please ensure words.txt is in the same directory as app.py"
    exit 1
fi

# Kill any existing Flask processes on port 5000
lsof -ti:5000 | xargs kill -9 2>/dev/null || true

echo "✅ All dependencies OK"
echo "📚 Dictionary file found"
echo ""
echo "Starting server on http://localhost:5000"
echo "Press Ctrl+C to stop the server"
echo ""
echo "================================================"
echo ""

# Start the Flask application
python3 app.py

