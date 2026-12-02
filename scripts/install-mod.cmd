@echo off
setlocal
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0mod-workflow.ps1" -Action Install
set "status=%errorlevel%"
pause
exit /b %status%
