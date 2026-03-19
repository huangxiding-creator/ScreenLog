@echo off
REM ScreenLog.py Startup Script for Windows
REM ========================================

echo ============================================
echo   ScreenLog.py - AI Work Activity Logger
echo ============================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.9+
    pause
    exit /b 1
)

REM Check if .env exists
if not exist .env (
    echo [INFO] .env file not found. Creating from template...
    copy .env.example .env
    echo [INFO] Please edit .env and add your ANTHROPIC_API_KEY
    echo.
    notepad .env
)

REM Install dependencies
echo [INFO] Installing dependencies...
pip install -r requirements.txt -q

REM Run ScreenLog
echo.
echo [INFO] Starting ScreenLog.py...
echo [INFO] Press Ctrl+C to stop
echo.
python ScreenLog.py

pause
