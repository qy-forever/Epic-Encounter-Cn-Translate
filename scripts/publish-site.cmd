@echo off
setlocal
py -3 -B "%~dp0site\publish.py"
set "status=%errorlevel%"
pause
exit /b %status%
