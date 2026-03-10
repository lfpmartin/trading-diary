@echo off
echo Starting Trading Diary Frontend...
echo ================================

REM Change to the frontend directory
cd /d "%~dp0frontend"

echo Current directory: %CD%

REM Check if package.json exists
if not exist "package.json" (
    echo ❌ package.json not found in %CD%
    echo Make sure you're in the correct directory
    pause
    exit /b 1
)

echo ✅ package.json found

REM Check if node_modules exists
if not exist "node_modules" (
    echo ❌ node_modules not found - dependencies not installed
    echo Run: npm install --legacy-peer-deps
    pause
    exit /b 1
)

echo ✅ Dependencies found

REM Start the frontend
echo 🚀 Starting React development server on http://localhost:3000
echo Press Ctrl+C to stop the server
echo ===================================
npm start