#!/bin/bash
set -e

# Function to handle kill signal
cleanup() {
    echo "Stopping processes..."
    # Kill all child processes of this script
    pkill -P $$ || true
    exit 0
}

trap cleanup SIGINT SIGTERM EXIT

echo "--- Installing dependencies ---"
# Backend
echo ">> Update python dependencies..."
uv sync

# Frontend
echo ">> Update frontend dependencies..."
cd frontend
npm install
cd ..

if [ "$1" == "--dev" ]; then
    echo "--- Starting in DEVELOPMENT mode (Hot Reload) ---"
    
    # Run backend with reload
    echo ">> Starting Backend (localhost:8000)..."
    uv run uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload &
    BACKEND_PID=$!
    
    # Run frontend dev server
    echo ">> Starting Frontend (localhost:5173)..."
    cd frontend
    npm run dev &
    FRONTEND_PID=$!
    
    wait $BACKEND_PID $FRONTEND_PID
else
    echo "--- Starting in PRODUCTION mode (Single Origin) ---"
    
    # Build frontend
    echo ">> Building frontend assets..."
    cd frontend
    npm run build
    cd ..
    
    # Run backend which serves static files
    echo ">> Starting Backend (localhost:8000) serving frontend..."
    uv run uvicorn backend.main:app --host 0.0.0.0 --port 8000
fi
