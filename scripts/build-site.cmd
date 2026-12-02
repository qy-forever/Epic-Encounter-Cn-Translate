@echo off
setlocal
py -3 "%~dp0site\export.py"
set "status=%errorlevel%"
if not "%status%"=="0" echo Site generation failed. Check the output above and Python 3 installation.
if "%status%"=="0" echo Open "%~dp0..\ascensions-site\dist\index.html" to view the site.
pause
exit /b %status%
