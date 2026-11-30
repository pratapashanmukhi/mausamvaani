@echo off
echo Starting MausamVaani Backend (Port 8000)...
start "MausamVaani Backend" cmd /k "backend\.venv\Scripts\uvicorn main:app --app-dir backend --port 8000"

timeout /t 2 /nobreak > nul

echo Starting MausamVaani Frontend (Port 3000)...
start "MausamVaani Frontend" cmd /k "cd frontend && npm.cmd run dev"

echo.
echo Both servers are starting! Open http://localhost:3000 in Chrome or Edge.
