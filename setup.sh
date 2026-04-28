#!/bin/bash

set -e

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "==============================="
echo "   TARA SETUP"
echo "==============================="

if command -v python3 >/dev/null 2>&1; then
    PYTHON="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON="python"
else
    echo "ERROR: Python not found. Install Python 3 first."
    exit 1
fi

echo "[1/4] Creating virtual environment..."
"$PYTHON" -m venv "$BASE_DIR/venv"

echo "[2/4] Activating virtual environment..."
source "$BASE_DIR/venv/Scripts/activate" 2>/dev/null || source "$BASE_DIR/venv/bin/activate"

echo "[3/4] Installing dependencies..."
python -m pip install --upgrade pip
python -m pip install -r "$BASE_DIR/requirements.txt"

echo "[4/4] Preparing local folders..."
mkdir -p "$BASE_DIR/data"
mkdir -p "$BASE_DIR/files_storage"

if [ ! -f "$BASE_DIR/.env" ]; then
    cp "$BASE_DIR/.env.example" "$BASE_DIR/.env"
    echo "Created .env from .env.example. Change MINERVA_PASSWORD before relying on the server."
fi

echo "==============================="
echo " SETUP COMPLETE - run ./start.sh"
echo "==============================="
