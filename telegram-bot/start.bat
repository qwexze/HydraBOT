@echo off
echo ========================================
echo   HydraDLC Telegram License System
echo ========================================
echo.

echo Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python 3.7+ from python.org
    pause
    exit /b 1
)

echo Installing dependencies...
python -m pip install pyTelegramBotAPI==4.14.0 flask==3.0.0

echo.
echo ========================================
echo   Starting Telegram Bot
echo ========================================
echo.
echo Bot is running...
echo Press Ctrl+C to stop
echo.

python bot.py

pause
