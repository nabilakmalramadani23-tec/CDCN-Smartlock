@echo off
setlocal
cd /d "%~dp0"
set "PYTHON_CMD=python"
if exist "..\..\CDCN-Face-Anti-Spoofing.pytorch-master\CDCN-Face-Anti-Spoofing.pytorch-master\.venv\Scripts\python.exe" set "PYTHON_CMD=..\..\CDCN-Face-Anti-Spoofing.pytorch-master\CDCN-Face-Anti-Spoofing.pytorch-master\.venv\Scripts\python.exe"
if exist ".venv\Scripts\python.exe" set "PYTHON_CMD=.venv\Scripts\python.exe"
"%PYTHON_CMD%" -u inferensi.py %*
if errorlevel 1 (
  echo Periksa petunjuk inferensi lokal di README.md.
  pause
  exit /b 1
)
if not defined CDCN_NO_OPEN start "" "output\inferensi.html"
