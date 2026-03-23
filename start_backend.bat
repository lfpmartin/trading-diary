@echo off
echo Starting Trading Diary Backend Server...
echo =========================================

REM Change to the backend directory
cd /d "%~dp0backend"

REM Check for virtual environment
set PYTHON_EXE=python
if exist "venv\Scripts\python.exe" (
    echo [INFO] Using virtual environment found in backend\venv
    set PYTHON_EXE=venv\Scripts\python.exe
) else (
    echo [WARNING] Virtual environment not found. Using system python.
    echo [INFO] It is recommended to create a virtual environment first.
)

REM Check if Python is working
%PYTHON_EXE% --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not working or not in PATH
    pause
    exit /b 1
)

REM Check if uvicorn is installed in the selected environment
%PYTHON_EXE% -c "import uvicorn" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] uvicorn is not installed in the current environment
    echo Installing uvicorn...
    %PYTHON_EXE% -m pip install uvicorn
    if errorlevel 1 (
        echo [ERROR] Failed to install uvicorn
        pause
        exit /b 1
    )
)

REM Start the server using the startup script
echo [INFO] Starting FastAPI server on http://localhost:8000
echo [INFO] Press Ctrl+C to stop the server
echo =========================================
%PYTHON_EXE% start_server.py
