@echo off
rem Sets up a clone on Windows (macOS and Linux: Development/setup.sh): the project's Python in
rem .venv, exactly as uv.lock says; the JavaScript type checker if Node.js is installed; and the
rem pre-commit hook. Safe to run again. Needs uv (https://docs.astral.sh/uv/); it downloads
rem Python 3.13 and the packages (about 500 MB with every group, measured on Windows; --core for pyserial alone).
rem
rem   Development\Setup.bat            everything: video tools, physics, ruff and mypy
rem   Development\Setup.bat --core     the core only: the mapper, the Control Room, the robot link
rem
rem Development/Platforms.md says what each system needs.
title Roost setup
cd /d "%~dp0.."
where uv >nul 2>nul
if errorlevel 1 (
  echo uv isn't installed. Install it ^(https://docs.astral.sh/uv/getting-started/installation/^),
  echo open a new window, and run this again.
  pause
  exit /b 1
)
if "%~1"=="--core" (
  echo == Python: the core ^(uv sync^)
  uv sync || goto failed
) else (
  echo == Python: everything ^(uv sync --all-groups^)
  uv sync --all-groups || goto failed
)
where npm >nul 2>nul
if errorlevel 1 (
  echo == Node.js isn't installed: check_all.py will skip the JavaScript checks ^(optional^).
) else (
  echo == JavaScript type checker ^(npm ci^)
  call npm ci || echo npm ci failed: the JavaScript type check will be skipped until it works.
)
git rev-parse --git-dir >nul 2>nul
if not errorlevel 1 (
  echo == Pre-commit hook ^(git config core.hooksPath Development/hooks^)
  git config core.hooksPath Development/hooks
)
echo.
echo Done. Start the Control Room: double-click Software\Control-Room\Start-Control-Room.bat
echo Run every check:              .venv\Scripts\python.exe Development\check_all.py
pause
exit /b 0
:failed
echo Setup stopped: see the message above.
pause
exit /b 1
