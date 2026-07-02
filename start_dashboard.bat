@echo off
echo ============================================
echo   SmartShield Dashboard Server
echo ============================================
echo.
echo Starting server...
echo.
python -m http.server 8000 --directory static
echo.
echo Press any key to exit...
pause >nul
