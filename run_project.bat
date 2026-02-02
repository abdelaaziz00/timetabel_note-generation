@echo off
echo Starting School Management System Setup...

REM Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH. Please install Python.
    pause
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist .venv (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate virtual environment
call .venv\Scripts\activate

REM Install dependencies
if exist requirements.txt (
    echo Installing dependencies...
    pip install -r requirements.txt
) else (
    echo requirements.txt not found! Skipping installation.
)

REM Check for output directory
if not exist output (
    mkdir output
)

REM Run the application
echo Starting Flask application...
set FLASK_APP=app.py
set FLASK_DEBUG=1
python app.py

pause
