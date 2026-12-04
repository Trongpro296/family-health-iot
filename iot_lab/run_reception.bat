@echo off
setlocal
cd /d "%~dp0"
set "SIGNAL_LAB_PYTHON=.venv-home\Scripts\python.exe"
if not exist "%SIGNAL_LAB_PYTHON%" (
  echo Chua co moi truong .venv-home. Xem tai lieu UI-01 de cai dat.
  pause
  exit /b 1
)
"%SIGNAL_LAB_PYTHON%" -m streamlit run reception.py --server.address=127.0.0.1 --server.port=8502 --browser.gatherUsageStats=false
pause
