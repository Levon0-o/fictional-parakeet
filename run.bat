@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo GeoHelper environment not found.
  echo Run the setup commands in README.md first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" app.py
