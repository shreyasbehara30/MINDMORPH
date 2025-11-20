@echo off
echo Starting MindMorph AI Server...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH
    echo Please install Python 3.8 or later
    pause
    exit /b 1
)

REM Check if pip is available
python -m pip --version >nul 2>&1
if errorlevel 1 (
    echo pip is not available
    echo Please ensure pip is installed with Python
    pause
    exit /b 1
)

REM Navigate to the script directory
cd /d "%~dp0"

REM Run the AI server startup script
python start_ai_server.py

pause
