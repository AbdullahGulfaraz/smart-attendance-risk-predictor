@echo off
REM Starts the whole application on http://localhost:5000  (MySQL must be running in XAMPP)
cd /d "%~dp0backend"
if not exist venv\Scripts\python.exe (
  echo Run setup.bat first.
  pause
  exit /b 1
)
start "" http://localhost:5000
venv\Scripts\python.exe run.py
pause
