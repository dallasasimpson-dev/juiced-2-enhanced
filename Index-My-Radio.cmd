@echo off
setlocal
if "%~1"=="" (
  echo Connect your PSP via USB and drag the Juiced 2 Radio folder onto this file.
  pause
  exit /b 1
)
where py >nul 2>nul
if errorlevel 1 (
  python "%~dp0index_radio.py" "%~f1"
) else (
  py -3 "%~dp0index_radio.py" "%~f1"
)
set "result=%errorlevel%"
pause
exit /b %result%
