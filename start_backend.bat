@echo off
echo Starting Trading Diary Backend Server...
echo =========================================

REM Change to the backend directory
cd /d "%~dp0backend"

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

REM Check if uvicorn is installed
python -c "import uvicorn" >nul 2>&1
if errorlevel 1 (
    echo ❌ uvicorn is not installed
    echo Installing uvicorn...
    pip install uvicorn
    if errorlevel 1 (
        echo ❌ Failed to install uvicorn
        pause
        exit /b 1
    )
)

REM Start the server using the startup script
echo 🚀 Starting FastAPI server on http://localhost:8000
echo Press Ctrl+C to stop the server
echo =========================================
python start_server.py
