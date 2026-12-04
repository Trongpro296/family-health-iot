@echo off
setlocal
set "ANTAM_CLI=C:\Users\Admin\AppData\Local\Programs\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe"
set "ANTAM_CLI_CONFIG=C:\Users\Admin\.arduinoIDE\arduino-cli.yaml"
set "ANTAM_HOME_BUILD=%~dp0..\..\.build\fw01-home"
if not exist "%ANTAM_HOME_BUILD%\HealthRawDirect.ino.bin" (
  echo Chua co binary HOME. Can bien dich lai truoc khi nap.
  pause
  exit /b 1
)
echo NAP HOME_ASSESSMENT da bien dich vao ESP32 - COM7.
echo Dong Serial Monitor cua Arduino IDE truoc khi tiep tuc.
echo Khong xoa toan bo flash, khong format, khong bat dieu khien do.
echo Nhan Ctrl+C de huy, hoac phim bat ky de bat dau nap.
pause >nul
"%ANTAM_CLI%" --config-file "%ANTAM_CLI_CONFIG%" upload --port COM7 --fqbn esp32:esp32:esp32 --input-dir "%ANTAM_HOME_BUILD%" "%~dp0."
set "ANTAM_UPLOAD_EXIT=%ERRORLEVEL%"
if "%ANTAM_UPLOAD_EXIT%"=="0" (
  echo Nap xong. Mo Serial Monitor COM7, 9600 baud de kiem tra HOME.
) else (
  echo Nap chua thanh cong. Giu nguyen log loi de kiem tra.
)
pause
exit /b %ANTAM_UPLOAD_EXIT%
