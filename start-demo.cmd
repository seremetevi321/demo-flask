@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    where py >nul 2>nul
    if errorlevel 1 (
        python -m venv .venv
    ) else (
        py -3 -m venv .venv
    )
    if errorlevel 1 goto failed
)

".venv\Scripts\python.exe" -c "import flask, requests, dotenv, langchain_gigachat" >nul 2>nul
if errorlevel 1 (
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto failed
)

echo Open http://127.0.0.1:5000 and enter user ID 1.
".venv\Scripts\python.exe" run_demo.py
if errorlevel 1 goto failed
exit /b 0

:failed
echo Setup failed. Check Python 3.10+ and the messages above.
pause
exit /b 1
