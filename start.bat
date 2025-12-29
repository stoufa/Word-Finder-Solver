@echo off
REM Word Finder Tools - Startup Script for Windows

echo ================================================
echo    Word Finder Tools Web Application
echo ================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.7 or higher from python.org
    pause
    exit /b 1
)

REM Check if Flask is installed
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Flask is not installed. Installing now...
    pip install flask
    if errorlevel 1 (
        echo [ERROR] Failed to install Flask
        echo Please run: pip install flask
        pause
        exit /b 1
    )
)

REM Check if words.txt exists
if not exist "words.txt" (
    echo [WARNING] words.txt not found
    echo Please ensure words.txt is in the same directory as app.py
    pause
    exit /b 1
)

echo [OK] All dependencies are installed
echo [OK] Dictionary file found
echo.
echo Starting server on http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
echo ================================================
echo.

REM Start the Flask application
python app.py

pause

