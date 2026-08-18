@echo off
setlocal

cd /d "%~dp0"

echo ==========================================
echo   Chicago Crime Capstone Web Application
echo ==========================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo Creating Python virtual environment...
    py -m venv .venv
    if errorlevel 1 (
        echo.
        echo Python was not found.
        echo Install Python 3.10+ and run this file again.
        pause
        exit /b 1
    )
)

echo Installing required packages...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt

if not exist "data\chicago_crime_dataset.csv" (
    echo.
    echo WARNING:
    echo The main CSV is missing.
    echo Copy chicago_crime_dataset.csv into the data folder.
    echo The static Use Case tabs will still open.
    echo.
)

echo Starting Flask application...
start "" ".venv\Scripts\python.exe" start_app.py

echo.
echo The browser should open automatically at:
echo http://127.0.0.1:5000
echo.
pause
