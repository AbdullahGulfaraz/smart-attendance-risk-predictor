@echo off
REM One-time setup on Windows. Needs Python 3.10 or newer.
cd /d "%~dp0backend"
where py >nul 2>nul && (py -3 -m venv venv) || (python -m venv venv)
if not exist venv\Scripts\python.exe goto :fail
venv\Scripts\python.exe -m pip install -r requirements.txt || goto :fail
venv\Scripts\python.exe make_env.py || goto :fail
venv\Scripts\python.exe -m ml.train_model || goto :fail
echo.
echo SETUP COMPLETE. Now: 1) start MySQL in XAMPP  2) import database\schema.sql  3) run run.bat
pause
exit /b 0
:fail
echo.
echo SETUP FAILED. Read the error above.
pause
exit /b 1
