@echo off
setlocal
cd /d "%~dp0"
set "ANTAM_PYTHON=..\iot_lab\.venv-home\Scripts\python.exe"
if not exist "%ANTAM_PYTHON%" (
  echo Chua co moi truong Python. Xem README.md.
  pause
  exit /b 1
)
echo Rollback giao dien HTML gia dinh hien co. Kiem tra site idle truoc khi mo.
"%ANTAM_PYTHON%" -B "%~dp0server.py" --port 8600 --frontend legacy --require-idle
pause
