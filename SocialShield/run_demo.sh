#!/usr/bin/env bash

# SocialShield AI - 1-Click Launch Script
# Starts both Backend (FastAPI :8000) and Frontend (Vite :3000)

echo "======================================================="
echo "   🛡️  SocialShield AI - Launching Transparency Engine "
echo "======================================================="

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PYTHON="${ROOT_DIR}/../.venv/bin/python"

if [ ! -f "$VENV_PYTHON" ]; then
    VENV_PYTHON="python3"
fi

echo "[*] Using Python: $VENV_PYTHON"

# 1. Start FastAPI Backend in background
echo "[*] Starting FastAPI Backend on http://localhost:8000..."
cd "$ROOT_DIR"
"$VENV_PYTHON" -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

sleep 2

# 2. Start Frontend Dev Server
echo "[*] Starting React Vite Frontend on http://localhost:3000..."
cd "$ROOT_DIR/frontend"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "======================================================="
echo "   ✅ SocialShield AI is Live!"
echo "   👉 Dashboard: http://localhost:3000"
echo "   👉 API Docs:  http://localhost:8000/docs"
echo "   👉 Press CTRL+C to terminate both servers"
echo "======================================================="

# Trap exit signals to terminate child processes cleanly
trap "echo '[*] Stopping SocialShield AI...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" SIGINT SIGTERM EXIT

wait
