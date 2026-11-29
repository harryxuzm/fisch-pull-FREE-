@echo off
setlocal
cd /d "%~dp0"
py -3.13 --version >nul 2>&1
if errorlevel 1 (
  echo Building requires Python 3.13 64-bit on the publisher PC.
  echo Get it from https://www.python.org/downloads/windows/
  echo End users will NOT need Python.
  pause
  exit /b 1
)
if not exist .build-env\Scripts\python.exe py -3.13 -m venv .build-env
if errorlevel 1 goto failed
.build-env\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto failed
.build-env\Scripts\python.exe -m pip install --only-binary=:all: -r requirements-build.txt
if errorlevel 1 goto failed
.build-env\Scripts\python.exe build_release.py
if errorlevel 1 goto failed
start "" explorer.exe "%cd%\dist"
echo Done. Test dist\FischPull.exe before sharing it.
pause
exit /b 0
:failed
echo Build failed. No release was published. Read the error above.
pause
exit /b 1
