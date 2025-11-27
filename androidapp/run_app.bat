@echo off
echo Installing required packages...
pip install -r requirements.txt

echo.
echo Getting your computer's IP address...
for /f "delims=[] tokens=2" %%a in ('ping -4 -n 1 %ComputerName% ^| findstr [') do set NetworkIP=%%a

echo.
echo Starting MediScan AI application...
echo.
echo ========================================
echo   ACCESS FROM YOUR PHONE:
echo   http://%NetworkIP%:8501
echo ========================================
echo.
echo Press Ctrl+C to stop the application
echo.

streamlit run medical_app.py --server.address=0.0.0.0 --server.port=8501
