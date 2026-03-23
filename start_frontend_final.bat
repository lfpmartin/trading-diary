@echo off
echo Starting Trading Diary Frontend...
echo ================================

REM Change to the frontend directory
cd /d "%~dp0frontend"

echo Current directory: %CD%

REM Check if package.json exists
if not exist "package.json" (
    echo [ERROR] package.json not found in %CD%
    echo Make sure you're in the correct directory
    pause
    exit /b 1
)

echo [OK] package.json found

REM Check if node_modules exists
if not exist "node_modules" (
    echo [ERROR] node_modules not found - dependencies not installed
    echo Run: npm install --legacy-peer-deps
    pause
    exit /b 1
)

echo [OK] Dependencies found

REM Start the frontend
echo [INFO] Starting React development server on http://localhost:3000
echo [INFO] Press Ctrl+C to stop the server
echo ===================================
npm start