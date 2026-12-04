@echo off
setlocal
cd /d "%~dp0"
set "ANTAM_PYTHON=..\iot_lab\.venv-home\Scripts\python.exe"
if not exist "%ANTAM_PYTHON%" (
  echo Chua co moi truong Python. Xem README.md.
  pause
  exit /b 1
)
echo React: can build frontend truoc. Kiem tra site idle; khong dung collector/firmware.
"%ANTAM_PYTHON%" -B "%~dp0server.py" --port 8600 --frontend react --snapshot --require-idle
pause
