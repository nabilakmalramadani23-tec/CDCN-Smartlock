@echo off
setlocal
cd /d "%~dp0"
python evaluasi.py
if errorlevel 1 (
  echo Periksa instalasi Python 3.11 dan file skor_awal.csv.
  pause
  exit /b 1
)
if not defined CDCN_NO_OPEN start "" "output\arsip.html"
