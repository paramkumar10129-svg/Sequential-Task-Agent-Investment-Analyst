@echo off
cd /d "%~dp0"
title Sequential Task Agent – Investment Analyst
color 0A

echo.
echo ============================================================
echo   Sequential Task Agent – Investment Analyst
echo   Powered by Google Gemini AI
echo ============================================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.9+
    pause
    exit /b 1
)

REM Install dependencies if needed
echo [1/3] Checking dependencies...
pip install -r requirements.txt --quiet --disable-pip-version-check
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)

echo [2/3] Starting Flask backend on port 5000...
start "Flask Backend" cmd /k "python app.py"

REM Wait for Flask to start
timeout /t 3 /nobreak >nul

echo [3/3] Starting Streamlit frontend on port 8501...
echo.
echo ============================================================
echo   Opening browser at: http://localhost:8501
echo   Flask API running at: http://localhost:5000
echo ============================================================
echo.

streamlit run streamlit_app.py --server.port 8501 --server.headless false --browser.gatherUsageStats false

pause
