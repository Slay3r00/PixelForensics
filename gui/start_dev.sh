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

echo "🔵 [1/3] Cleaning up ports..."
fuser -k $PORT_FRONTEND/tcp > /dev/null 2>&1
fuser -k $PORT_BACKEND/tcp > /dev/null 2>&1
sleep 1

echo "🔵 [2/3] Starting Backend..."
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

echo "🔵 [3/3] Starting Frontend (Next.js)..."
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

echo "   Waiting for frontend to respond on port $PORT_FRONTEND..."
echo "   (This may take a few seconds for Next.js to compile)"

# Visual polling loop
MAX_RETRIES=30
COUNT=0
while ! curl -s "http://localhost:$PORT_FRONTEND" > /dev/null; do
    echo -n "."
    sleep 1
    COUNT=$((COUNT+1))
    if [ $COUNT -ge $MAX_RETRIES ]; then
        echo ""
        echo "❌ Timeout waiting for Frontend!"
        echo "   Last lines of logs/frontend.log:"
        tail -n 10 $LOG_DIR/frontend.log
        kill $BACKEND_PID 2>/dev/null
        kill $FRONTEND_PID 2>/dev/null
        exit 1
    fi
done
echo ""
echo "✅ Connection established!"

echo ""
echo "✅ Servers are running!"
echo "   Backend: http://localhost:$PORT_BACKEND"
echo "   Frontend: http://localhost:$PORT_FRONTEND"
echo "   Open http://localhost:$PORT_FRONTEND in your browser."

# Cleanup function
cleanup() {
    echo ""
    echo "🔴 Shutting down..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    fuser -k $PORT_FRONTEND/tcp > /dev/null 2>&1
    fuser -k $PORT_BACKEND/tcp > /dev/null 2>&1
    exit
}

trap cleanup SIGINT SIGTERM EXIT

# Keep script running
wait $FRONTEND_PID
