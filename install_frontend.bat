@echo off
echo Installing frontend dependencies...
echo ================================

REM Change to the frontend directory
cd /d "%~dp0frontend"

REM Install dependencies
npm install

if errorlevel 1 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
)

echo ✅ Frontend dependencies installed successfully!
echo Now you can start the frontend with: npm start
pause