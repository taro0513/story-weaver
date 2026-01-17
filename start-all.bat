@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo Story Weaver - Full Stack Startup
echo ========================================
echo.

REM Check virtual environment
if not exist ".venv" (
    echo [ERROR] Virtual environment not found!
    echo Please run: python -m venv .venv
    pause
    exit /b 1
)

REM Check Node.js
where node >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not found!
    echo Please install Node.js from https://nodejs.org/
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
echo [1/5] Activating virtual environment...
call .venv\Scripts\activate.bat

REM Check database
echo [2/5] Checking database connection...
docker compose ps postgres >nul 2>&1
if errorlevel 1 (
    echo [WARNING] PostgreSQL container not running!
    echo Starting database...
    docker compose up -d postgres
    echo Waiting for database...
    timeout /t 5 /nobreak >nul
)

REM Install/update Python dependencies
echo [3/5] Checking Python dependencies...
pip list | findstr "fastapi" >nul 2>&1
if errorlevel 1 (
    echo Installing Python dependencies...
    pip install -r requirements.txt
)

REM Check frontend dependencies
echo [4/5] Checking frontend dependencies...
if not exist "frontend\node_modules" (
    echo Installing frontend dependencies...
    cd frontend
    call npm install
    cd ..
)

REM Start servers
echo [5/5] Starting servers...
echo.
echo ========================================
echo Starting Backend and Frontend...
echo.
echo Backend:  http://localhost:3000
echo Frontend: http://localhost:5173
echo API Docs: http://localhost:3000/docs
echo.
echo Press Ctrl+C to stop all servers
echo ========================================
echo.

REM Start backend in background
echo Starting backend server...
start /B python main.py

REM Wait for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend
echo Starting frontend dev server...
cd frontend
call npm run dev
