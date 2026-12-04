@echo off
setlocal
cd /d "%~dp0"
set "ANTAM_PYTHON=..\iot_lab\.venv-home\Scripts\python.exe"
if not exist "%ANTAM_PYTHON%" (
  echo Chua co moi truong Python. Xem README.md.
  pause
  exit /b 1
)
"%ANTAM_PYTHON%" -B worker.py
pause
