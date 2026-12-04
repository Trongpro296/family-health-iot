@echo off
setlocal
cd /d "%~dp0"
set "SIGNAL_LAB_PYTHON=.venv-home\Scripts\python.exe"
if not exist "%SIGNAL_LAB_PYTHON%" set "SIGNAL_LAB_PYTHON=.venv\Scripts\python.exe"
if not exist "%SIGNAL_LAB_PYTHON%" (
  echo Tao moi truong: py -m venv .venv-home
  echo Cai thu vien: .venv-home\Scripts\python.exe -m pip install -r requirements.txt
  pause
  exit /b 1
)
"%SIGNAL_LAB_PYTHON%" -m streamlit run web.py
pause
