#!/bin/bash

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"

# Auto-setup if venv doesn't exist
if [ ! -d "$BASE_DIR/venv" ]; then
    echo "No venv found. Running setup first..."
    bash "$BASE_DIR/setup.sh" || exit 1
fi

# Activate venv (works on both Windows/Git Bash and Linux/Mac)
source "$BASE_DIR/venv/Scripts/activate" 2>/dev/null || source "$BASE_DIR/venv/bin/activate" || {
    echo "ERROR: Could not activate venv. Run setup.sh first."
    exit 1
}

echo "Cleaning old ports..."
fuser -k 5000/tcp 2>/dev/null
fuser -k 5001/tcp 2>/dev/null

echo "==============================="
echo "   STARTING TARA SYSTEM"
echo "==============================="

echo "[1/3] Starting Ollama..."
ollama serve > /tmp/ollama.log 2>&1 &

sleep 5

echo "[2/3] Starting TARA Core..."
cd "$BASE_DIR" || exit 1
python core/server.py > /tmp/tara.log 2>&1 &

sleep 3

echo "[3/3] Starting Minerva UI..."
cd "$BASE_DIR/subordinates/minerva" || exit 1
python app.py > /tmp/minerva.log 2>&1 &

echo "==============================="
echo " SYSTEM ONLINE"
echo "==============================="
echo ""
echo " Minerva UI  →  http://localhost:5000"
echo " TARA Core   →  http://localhost:5001"
echo ""

wait