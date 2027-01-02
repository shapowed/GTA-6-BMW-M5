@echo off
if not exist "%~dp0installer\install.ps1" echo Unzip the whole download first: right-click the ZIP, "Extract All", then run this file in the new folder.& echo.& pause & exit /b 1
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0installer\install.ps1" -Remove
echo.
pause
