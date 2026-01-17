@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo Starting Frontend Dev Server Only
echo ========================================
echo.

REM Check Node.js
where node >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not found!
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

REM Check frontend dependencies
if not exist "frontend\node_modules" (
    echo [1/2] Installing frontend dependencies...
    cd frontend
    call npm install
    cd ..
) else (
    echo [1/2] Frontend dependencies OK
)

REM Start frontend
echo [2/2] Starting frontend dev server...
echo.
echo ========================================
echo Frontend: http://localhost:5173
echo.
echo Make sure backend is running on port 3000
echo Press Ctrl+C to stop
echo ========================================
echo.

cd frontend
call npm run dev
