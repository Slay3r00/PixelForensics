#!/bin/bash

# Configuration
PORT_FRONTEND=3001
PORT_BACKEND=8000
LOG_DIR="logs"

# Ensure log directory exists
mkdir -p $LOG_DIR
# Clear old logs
echo "" > $LOG_DIR/backend.log
echo "" > $LOG_DIR/frontend.log

echo "🔵 [1/4] Cleaning up ports..."
fuser -k $PORT_FRONTEND/tcp > /dev/null 2>&1
fuser -k $PORT_BACKEND/tcp > /dev/null 2>&1
sleep 2

echo "🔵 [2/4] Starting Backend..."
cd ..
venv/bin/python3 -m gui.backend.api > gui/$LOG_DIR/backend.log 2>&1 &
BACKEND_PID=$!
cd gui
echo "   Backend PID: $BACKEND_PID"

# Check if Backend is alive
sleep 1
if ! kill -0 $BACKEND_PID 2>/dev/null; then
    echo "❌ Backend failed to start! Check logs/backend.log"
    cat $LOG_DIR/backend.log
    exit 1
fi

echo "🔵 [3/4] Starting Frontend (Next.js)..."
# Use local binary directly to avoid npx prompts/delays
./node_modules/.bin/next dev -p $PORT_FRONTEND > $LOG_DIR/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "   Frontend PID: $FRONTEND_PID"

# Check if Frontend is alive
sleep 2
if ! kill -0 $FRONTEND_PID 2>/dev/null; then
    echo "❌ Frontend failed to start! Check logs/frontend.log"
    cat $LOG_DIR/frontend.log
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

# Wait for Frontend to be ready
echo "   Waiting for frontend to satisfy health check on port $PORT_FRONTEND..."
# Use wait-on with a timeout to prevent infinite hang
# But standard npx wait-on is fine if process is running.
npx wait-on http://localhost:$PORT_FRONTEND

echo "🔵 [4/4] Starting Electron..."
npm run electron > $LOG_DIR/electron.log 2>&1 &
ELECTRON_PID=$!
echo "   Electron PID: $ELECTRON_PID"

# Cleanup function
cleanup() {
    echo ""
    echo "🔴 Shutting down..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    kill $ELECTRON_PID 2>/dev/null
    fuser -k $PORT_FRONTEND/tcp > /dev/null 2>&1
    fuser -k $PORT_BACKEND/tcp > /dev/null 2>&1
    exit
}

trap cleanup SIGINT SIGTERM EXIT
wait $ELECTRON_PID
