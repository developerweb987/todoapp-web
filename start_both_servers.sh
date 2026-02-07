#!/bin/bash

# Script to run both frontend and backend for the Todo Application

echo "Starting the Todo Application..."

echo
echo "Step 1: Ensure backend is running on port 8000"
echo "If you get a port binding error, check if another process is using port 8000"
echo "You can check with: lsof -i :8000"

echo
echo "Step 2: Initialize database if not already done"
python init_db.py

echo
echo "Step 3: Starting backend server..."
cd backend
echo "Starting backend server..."
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Wait a moment for the backend to start
sleep 2

# Check if backend started successfully
if ps -p $BACKEND_PID > /dev/null; then
    echo "Backend server started with PID: $BACKEND_PID"
else
    echo "Failed to start backend server"
    exit 1
fi

# Move to parent directory and start frontend
cd ..

echo
echo "Step 4: Starting frontend server..."
cd frontend
echo "Make sure you're in the frontend directory and have installed dependencies with npm install"

# Install dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install
fi

echo "Starting frontend server..."
npm run dev &

echo
echo "Servers should now be running!"
echo "- Backend API: http://localhost:8000"
echo "- Frontend: http://localhost:3000 (usually)"
echo "- API Documentation: http://localhost:8000/docs"
echo
echo "Press Ctrl+C to stop both servers"
echo

# Wait for both processes to finish
wait