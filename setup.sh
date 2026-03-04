#!/bin/bash

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "==============================="
echo "   TARA SETUP"
echo "==============================="

# Check python
if ! command -v python &>/dev/null && ! command -v python3 &>/dev/null; then
    echo "ERROR: Python not found. Install Python first."
    exit 1
fi

PYTHON=$(command -v python3 || command -v python)

echo "[1/3] Creating virtual environment..."
$PYTHON -m venv "$BASE_DIR/venv"

echo "[2/3] Activating virtual environment..."
source "$BASE_DIR/venv/Scripts/activate" 2>/dev/null || source "$BASE_DIR/venv/bin/activate"

echo "[3/3] Installing dependencies..."
pip install --upgrade pip
pip install -r "$BASE_DIR/requirements.txt"

echo "==============================="
echo " SETUP COMPLETE — run ./start.sh"
echo "==============================="