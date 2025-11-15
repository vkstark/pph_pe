@echo off
REM PhonePe Pulse Project - Quick Start Script (Windows)
REM This script automates the setup and launch process

echo ======================================================================
echo   PhonePe Pulse Transaction Insights - Quick Start
echo ======================================================================
echo.

REM Check Python installation
echo 1. Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)
echo    Done: Python found

REM Check if virtual environment exists
echo.
echo 2. Setting up virtual environment...
if not exist "venv" (
    python -m venv venv
    echo    Done: Virtual environment created
) else (
    echo    Done: Virtual environment already exists
)

REM Activate virtual environment
echo.
echo 3. Activating virtual environment...
call venv\Scripts\activate.bat
echo    Done: Virtual environment activated

REM Install dependencies
echo.
echo 4. Installing dependencies...
python -m pip install -q --upgrade pip
python -m pip install -q -r requirements.txt
echo    Done: Dependencies installed

REM Check if data exists
echo.
echo 5. Checking PhonePe Pulse data...
if not exist "phonepe_data\data" (
    echo    Data not found. Cloning repository...
    git clone https://github.com/PhonePe/pulse.git phonepe_data
    echo    Done: Data cloned successfully
) else (
    echo    Done: Data directory found
)

REM Check if database exists
echo.
echo 6. Checking database...
if not exist "phonepe_pulse.db" (
    echo    Database not found. Running data extraction...
    echo    This may take 5-10 minutes...
    python src\database_loader.py
    echo    Done: Database created and data loaded
) else (
    echo    Done: Database file found
)

echo.
echo ======================================================================
echo   Setup Complete!
echo ======================================================================
echo.
echo Starting Streamlit dashboard...
echo The dashboard will open in your browser at http://localhost:8501
echo.
echo Press Ctrl+C to stop the server
echo.

REM Launch Streamlit
streamlit run app.py

pause
