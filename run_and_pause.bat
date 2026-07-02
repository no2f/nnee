@echo off
echo ========================================
echo Starting Smart Security Gateway...
echo ========================================
echo.
cd /d "%~dp0"
python gateway.py
echo.
echo ========================================
echo Server has stopped. Press any key to exit...
echo ========================================
pause >nul
