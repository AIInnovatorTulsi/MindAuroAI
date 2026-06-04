@echo off
echo.
echo  ================================================
echo    MindForge AI — Launching...
echo  ================================================
echo.

:: Use python -m streamlit to ensure the correct Python environment is used
:: This avoids "No module named 'google.genai'" errors from mismatched environments
python -m streamlit run app.py --server.port 8501 --browser.gatherUsageStats false

pause
