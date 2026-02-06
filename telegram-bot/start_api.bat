@echo off
echo ========================================
echo   HydraDLC API Server
echo ========================================
echo.

echo Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    pause
    exit /b 1
)

echo Installing Flask...
pip install flask

echo.
echo ========================================
echo   Starting API Server
echo ========================================
echo.
echo Server running on http://localhost:5000
echo Press Ctrl+C to stop
echo.

python api_server.py

pause
