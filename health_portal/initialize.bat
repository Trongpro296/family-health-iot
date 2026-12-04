@echo off
setlocal
cd /d "%~dp0"
echo Khoi tao An Tam: chi database antam_home.
echo Dung URI quan tri cu mot lan trong RAM, khong sao chep sang cau hinh moi.
echo Mat khau nhap sau day la mat khau dang nhap website, khong phai Atlas.
"..\iot_lab\.venv-home\Scripts\python.exe" -B -X utf8 initialize.py --use-legacy-admin --apply
pause
