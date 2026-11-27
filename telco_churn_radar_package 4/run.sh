#!/usr/bin/env bash
set -e

echo "========================================================"
echo "  Launching Multi-Page Application via FastAPI"
echo "========================================================"

if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3.9+ is not installed or not in your PATH."
    exit 1
fi

if [ ! -d ".venv" ]; then
    echo "[INFO] Creating virtual environment in .venv..."
    python3 -m venv .venv
fi

echo "[INFO] Activating virtual environment..."
source .venv/bin/activate

echo "[INFO] Installing required dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "========================================================"
echo "  Server Running on http://localhost:8000"
echo "  Multi-Page App: http://localhost:8000"
echo "  API Swagger: http://localhost:8000/docs"
echo "========================================================"
python -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload
