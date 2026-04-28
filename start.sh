#!/bin/bash

set -e

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"

if [ ! -d "$BASE_DIR/venv" ]; then
    echo "No venv found. Running setup first..."
    bash "$BASE_DIR/setup.sh"
fi

source "$BASE_DIR/venv/Scripts/activate" 2>/dev/null || source "$BASE_DIR/venv/bin/activate" || {
    echo "ERROR: Could not activate venv. Run setup.sh first."
    exit 1
}

if [ ! -f "$BASE_DIR/.env" ]; then
    cp "$BASE_DIR/.env.example" "$BASE_DIR/.env"
    echo "Created .env from .env.example. Change MINERVA_PASSWORD when you can."
fi

if ! command -v ollama >/dev/null 2>&1; then
    echo "ERROR: Ollama is not installed or not on PATH."
    echo "Install Ollama on the server PC first, then run ./start.sh again."
    exit 1
fi

mkdir -p "$BASE_DIR/data"
mkdir -p "$BASE_DIR/files_storage"

echo "Cleaning old local ports..."
if command -v fuser >/dev/null 2>&1; then
    fuser -k 5000/tcp 2>/dev/null || true
    fuser -k 5001/tcp 2>/dev/null || true
fi

echo "==============================="
echo "   STARTING TARA SYSTEM"
echo "==============================="

echo "[1/3] Starting Ollama..."
ollama serve > "$BASE_DIR/ollama.log" 2>&1 &

sleep 5

if ! ollama list | grep -q "llama3.2:1b"; then
    echo "[1.5/3] Pulling llama3.2:1b model..."
    ollama pull llama3.2:1b || {
        echo "ERROR: Could not pull llama3.2:1b. Check internet once, or pull the model manually."
        exit 1
    }
fi

echo "[2/3] Starting TARA Core..."
cd "$BASE_DIR"
python core/server.py > "$BASE_DIR/tara.log" 2>&1 &

sleep 3

echo "[3/3] Starting Minerva UI..."
cd "$BASE_DIR/subordinates/minerva"
python app.py > "$BASE_DIR/minerva.log" 2>&1 &

echo "==============================="
echo " SYSTEM ONLINE"
echo "==============================="
echo ""
echo " Minerva UI  ->  http://localhost:5000"
echo " TARA Core   ->  http://localhost:5001"
echo ""

wait
