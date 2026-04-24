@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
call venv\Scripts\activate.bat
echo.
echo Backend starting...
echo API Docs: http://127.0.0.1:8001/docs
echo.
python -m uvicorn api.main:app --host 127.0.0.1 --port 8001 --reload
echo.
echo [Backend stopped]
pause
