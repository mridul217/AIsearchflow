#!/bin/bash

# Kill ports if running
kill -9 $(lsof -t -i:8000) 2>/dev/null
kill -9 $(lsof -t -i:5173) 2>/dev/null
kill -9 $(lsof -t -i:3000) 2>/dev/null

echo "Starting SearchFlow.ai Stack..."

# 1. Backend
echo "Starting Backend..."
cd backend
source venv/bin/activate
uvicorn main:app --reload --port 8000 &
BACKEND_PID=$!
cd ..

# 2. Widget (Dev mode)
echo "Starting Widget Dev Server..."
cd widget
npm run dev -- --port 3000 &
WIDGET_PID=$!
cd ..

# 3. Dashboard
echo "Starting Dashboard..."
cd dashboard
npm run dev -- --port 5173 &
DASHBOARD_PID=$!
cd ..

echo "Stack is running!"
echo "Backend: http://localhost:8000/docs"
echo "Widget Demo: http://localhost:3000"
echo "Dashboard: http://localhost:5173"

wait $BACKEND_PID $WIDGET_PID $DASHBOARD_PID
