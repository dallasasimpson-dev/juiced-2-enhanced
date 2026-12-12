@echo off
setlocal
title Juiced 2 Enhanced - v001
echo Juiced 2 Enhanced / v001
echo.
py -3 -c "import sys;sys.exit(sys.version_info<(3,8) or sys.maxsize<2**32)" >nul 2>nul
if not errorlevel 1 goto launcher
python -c "import sys; sys.exit(sys.version_info<(3,8) or sys.maxsize<2**32)" >nul 2>nul
if not errorlevel 1 goto python
echo 64-bit Python 3.8 or newer is required. Install it from python.org and run this file again.
pause
exit /b 1
:launcher
py -3 "%~dp0Install.py" %*
goto done
:python
python "%~dp0Install.py" %*
:done
set "RESULT=%ERRORLEVEL%"
echo.
pause
exit /b %RESULT%
