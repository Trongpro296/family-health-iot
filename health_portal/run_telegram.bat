@echo off
chcp 65001 >nul
cd /d "%~dp0"
"..\iot_lab\.venv-home\Scripts\python.exe" -B telegram_reminders.py
pause
