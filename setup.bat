@echo off
echo.
echo  ================================================
echo    MindForge AI — Setup
echo  ================================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo  [ERROR] Python not found. Install Python 3.9+ from python.org
    pause
    exit /b 1
)

echo  [1/3] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

echo  [2/3] Installing dependencies...
python -m pip install --upgrade pip -q
python -m pip uninstall google-generativeai -y 2>nul
python -m pip install streamlit google-genai python-dotenv pyvis networkx reportlab python-docx SpeechRecognition pyttsx3 Pillow requests

echo  [3/3] Setup complete!
echo.
echo  ================================================
echo    To run: launch.bat   OR   streamlit run app.py
echo  ================================================
echo.
pause
