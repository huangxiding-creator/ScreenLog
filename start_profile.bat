@echo off
REM DigitalProfile.py Launcher for Windows
REM AI-Powered Personal Digital Profile Analyzer

echo ============================================================
echo   DigitalProfile.py - Personal Digital Profile Analyzer
echo ============================================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.9+
    pause
    exit /b 1
)

REM Set working directory
cd /d "%~dp0"

REM Check if virtual environment exists
if not exist "venv" (
    echo [INFO] Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check dependencies
echo [INFO] Checking dependencies...
pip install -r requirements-profile.txt --quiet

REM Check .env file
if not exist ".env" (
    echo.
    echo [WARNING] .env file not found!
    echo Please create .env file with your Zhipu API key:
    echo   ZHIPU_API_KEY=your_api_key_here
    echo.
    echo You can get a free API key from: https://open.bigmodel.cn/
    echo.
    copy .env.example .env
    echo Please edit .env file and run again.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo   Available Commands:
echo ============================================================
echo.
echo   1. Quick Scan     - Scan and index files
echo   2. Generate Profile - Create personal profile report
echo   3. Full Pipeline  - Scan + Index + Profile + Report
echo   4. Ask Question   - Query your files with AI
echo   5. Interactive Q^&A
echo   6. Show Statistics
echo   7. Exit
echo.
set /p choice="Enter your choice (1-7): "

if "%choice%"=="1" (
    echo.
    set /p paths="Enter paths to scan (space-separated, or press Enter for default): "
    if "%paths%"=="" (
        python DigitalProfile.py --scan
    ) else (
        python DigitalProfile.py --scan --paths %paths%
    )
)

if "%choice%"=="2" (
    python DigitalProfile.py --profile
)

if "%choice%"=="3" (
    echo.
    set /p paths="Enter paths to scan (space-separated, or press Enter for default): "
    if "%paths%"=="" (
        python DigitalProfile.py --full
    ) else (
        python DigitalProfile.py --full --paths %paths%
    )
)

if "%choice%"=="4" (
    echo.
    set /p question="Enter your question: "
    python DigitalProfile.py --ask "%question%"
)

if "%choice%"=="5" (
    python DigitalProfile.py --qa
)

if "%choice%"=="6" (
    python DigitalProfile.py --stats
)

if "%choice%"=="7" (
    echo Goodbye!
    exit /b 0
)

echo.
echo ============================================================
pause
