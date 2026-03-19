#!/bin/bash
# ScreenLog.py Startup Script for Linux/macOS
# ============================================

echo "============================================"
echo "  ScreenLog.py - AI Work Activity Logger"
echo "============================================"
echo

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python3 not found. Please install Python 3.9+"
    exit 1
fi

# Check if .env exists
if [ ! -f .env ]; then
    echo "[INFO] .env file not found. Creating from template..."
    cp .env.example .env
    echo "[INFO] Please edit .env and add your ANTHROPIC_API_KEY"
    echo
    ${EDITOR:-nano} .env
fi

# Install dependencies
echo "[INFO] Installing dependencies..."
pip3 install -r requirements.txt -q

# Run ScreenLog
echo
echo "[INFO] Starting ScreenLog.py..."
echo "[INFO] Press Ctrl+C to stop"
echo
python3 ScreenLog.py
