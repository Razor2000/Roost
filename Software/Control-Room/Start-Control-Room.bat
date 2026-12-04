@echo off
rem The Robot Control Room on this PC: starts serve.py, opens http://127.0.0.1:8770/ and
rem restarts the server whenever the project's Python changes (watch.py). In this window:
rem R restarts the server now, Q stops it (so does Ctrl+C, or closing the window).
rem Optional: a port, e.g.  Start-Control-Room.bat 8771
title Robot Control Room (serve.py)
cd /d "%~dp0..\.."
if not exist ".venv\Scripts\python.exe" (
  echo The project's Python isn't set up yet. In this folder run:  uv sync --all-groups
  pause
  exit /b 1
)
".venv\Scripts\python.exe" "Software\Control-Room\watch.py" %*
if errorlevel 1 pause
