@echo off
setlocal
py -3 -m unittest discover -s "%~dp0site" -p "test_*.py"
set "status=%errorlevel%"
pause
exit /b %status%
