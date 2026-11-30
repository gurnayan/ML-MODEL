#!/usr/bin/env bash
set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Detect working Python with required packages
VENV_PYTHON="${ROOT_DIR}/../.venv/bin/python"
if [ -x "$VENV_PYTHON" ] && "$VENV_PYTHON" -c "import uvicorn, fastapi, bcrypt" 2>/dev/null; then
    PYTHON_CMD="$VENV_PYTHON"
elif python3 -c "import uvicorn, fastapi, bcrypt" 2>/dev/null; then
    PYTHON_CMD="python3"
elif python -c "import uvicorn, fastapi, bcrypt" 2>/dev/null; then
    PYTHON_CMD="python"
else
    echo "[!] Error: No python environment found with required packages (uvicorn, fastapi, bcrypt)."
    exit 1
fi

FRONTEND_PID=""
BACKEND_PID=""
FRONTEND_PORT=3000

backend_ready() {
    curl -fsS --max-time 2 http://127.0.0.1:8000/health 2>/dev/null | grep -q '"status":"healthy"'
}

frontend_ready() {
    curl -fsS --max-time 2 "http://127.0.0.1:${1}/" 2>/dev/null | grep -qi 'SocialShield'
}

port_in_use() {
    command -v lsof >/dev/null 2>&1 &&
        lsof -nP -iTCP:"$1" -sTCP:LISTEN >/dev/null 2>&1
}

free_port() {
    local port="$1"
    if port_in_use "$port"; then
        echo "[*] Port $port is currently in use. Cleaning up stale process..."
        lsof -tiTCP:"$port" -sTCP:LISTEN | xargs kill -9 2>/dev/null || true
        sleep 1
    fi
}

cleanup() {
    echo ""
    echo "[*] Stopping SocialShield AI services..."
    if [ -n "$FRONTEND_PID" ]; then
        kill "$FRONTEND_PID" 2>/dev/null || true
    fi
    if [ -n "$BACKEND_PID" ]; then
        kill "$BACKEND_PID" 2>/dev/null || true
    fi
    exit 0
}

trap cleanup EXIT INT TERM

echo "=================================================="
echo "         Starting SocialShield AI System          "
echo "=================================================="

# 1. Start / Verify Backend
echo "[*] Checking FastAPI backend on port 8000..."
if backend_ready; then
    echo "[+] Healthy backend already running at http://localhost:8000"
else
    free_port 8000
    cd "$ROOT_DIR"
    echo "[*] Launching backend server..."
    "$PYTHON_CMD" -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 &
    BACKEND_PID=$!

    for ((attempt = 0; attempt < 25; attempt++)); do
        if backend_ready; then
            break
        fi
        sleep 1
    done

    if ! backend_ready; then
        echo "[!] Backend failed to start. Please check logs."
        exit 1
    fi
    echo "[+] Backend is online and healthy at http://localhost:8000"
fi

# 2. Start / Verify Frontend
echo "[*] Checking React frontend..."
if frontend_ready "$FRONTEND_PORT"; then
    echo "[+] Frontend already running at http://localhost:${FRONTEND_PORT}"
else
    while port_in_use "$FRONTEND_PORT" && ! frontend_ready "$FRONTEND_PORT"; do
        FRONTEND_PORT=$((FRONTEND_PORT + 1))
    done

    cd "$ROOT_DIR/frontend"
    echo "[*] Launching frontend on port ${FRONTEND_PORT}..."
    npm run dev -- --host 0.0.0.0 --port "$FRONTEND_PORT" --strictPort &
    FRONTEND_PID=$!

    for ((attempt = 0; attempt < 25; attempt++)); do
        if frontend_ready "$FRONTEND_PORT"; then
            break
        fi
        sleep 1
    done

    if ! frontend_ready "$FRONTEND_PORT"; then
        echo "[!] Frontend failed to start on port ${FRONTEND_PORT}."
        exit 1
    fi
    echo "[+] Frontend is ready at http://localhost:${FRONTEND_PORT}"
fi

echo ""
echo "=================================================="
echo " ✅ SocialShield AI is fully running!             "
echo "    • App URL:   http://localhost:${FRONTEND_PORT}"
echo "    • API Docs:  http://localhost:8000/docs       "
echo "    • Sign In / Sign Up is fully enabled!         "
echo "=================================================="
echo "Press Ctrl+C to stop all services."
echo ""

wait
