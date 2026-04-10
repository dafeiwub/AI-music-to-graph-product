#!/bin/bash
echo "Starting AI Music Transcriber Backend..."
echo ""

# 检查虚拟环境是否存在
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo ""
    echo "Activating virtual environment..."
    source venv/bin/activate
    echo ""
    echo "Installing dependencies..."
    pip install -r requirements.txt
else
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

echo ""
echo "Starting server..."
python run.py