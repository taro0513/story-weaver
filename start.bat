

@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo Story Weaver - Minecraft Story Generator
echo ========================================
echo.

REM Check virtual environment
if not exist ".venv" (
    echo [ERROR] Virtual environment not found!
    echo Please run: python -m venv .venv
    pause
    exit /b 1
)

REM Check environment file
if not exist ".env" (
    echo [WARNING] .env file not found!
    echo Copying .env.example to .env
    copy .env.example .env
    echo.
    echo [IMPORTANT] Please edit .env and set:
    echo   - DATABASE_URL
    echo   - ANTHROPIC_API_KEY
    echo.
    notepad .env
    pause
)

REM Activate virtual environment
echo [1/4] Activating virtual environment...
call .venv\Scripts\activate.bat

REM Check database
echo [2/4] Checking database connection...
docker compose ps postgres >nul 2>&1
if errorlevel 1 (
    echo [WARNING] PostgreSQL container not running!
    echo Starting database...
    docker compose up -d postgres
    echo Waiting for database...
    timeout /t 5 /nobreak >nul
)

REM Install/update dependencies
echo [3/4] Checking Python dependencies...
pip list | findstr "fastapi" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
)

REM Start server
echo [4/4] Starting FastAPI server...
echo.
echo ========================================
echo Backend Server Starting...
echo.
echo Access URLs:
echo   - API: http://localhost:3000
echo   - API Docs: http://localhost:3000/docs
echo   - ReDoc: http://localhost:3000/redoc
echo.
echo Press Ctrl+C to stop server
echo ========================================
echo.

python main.py
