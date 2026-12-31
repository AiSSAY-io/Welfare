@echo off
rem AiSSAY Welfare: double-click to start. Nothing to type.
cd /d "%~dp0"
if not exist "welfare_start.py" (
  echo.
  echo   This was started from inside the zip, and the rest of Welfare is still packed in it.
  echo.
  echo     1. Close this window.
  echo     2. Right-click the file you downloaded and choose "Extract All".
  echo     3. Open the folder it makes, and double-click "Start Welfare" there.
  echo.
  if "%AISSAY_DESK_NO_BROWSER%"=="" pause
  exit /b 1
)
set PY=
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,9) else 1)" >nul 2>&1 && set PY=py -3
if "%PY%"=="" python -c "import sys; sys.exit(0 if sys.version_info >= (3,9) else 1)" >nul 2>&1 && set PY=python
if "%PY%"=="" (
  echo.
  echo   Welfare needs Python to run, and this computer does not have a new enough one yet.
  echo   Python is a free program from python.org. Welfare needs version 3.9 or newer.
  echo.
  echo     1. Go to https://www.python.org/downloads/
  echo     2. Press the Download button and open the file it gives you.
  echo     3. Follow its steps to the end.
  echo     4. Come back and double-click this again.
  echo.
  if not "%AISSAY_DESK_NO_BROWSER%"=="" exit /b 1
  echo   Press any key to open that page now, or close this window.
  pause >nul
  start "" "https://www.python.org/downloads/"
  exit /b 1
)
%PY% welfare_start.py %*
if "%AISSAY_DESK_NO_BROWSER%"=="" pause
