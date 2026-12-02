#!/bin/sh
# Sets up a clone on macOS or Linux (Windows: Development\Setup.bat): the project's Python in
# .venv, exactly as uv.lock says; the JavaScript type checker if Node.js is installed; and the
# pre-commit hook. Safe to run again. Needs uv (https://docs.astral.sh/uv/); it downloads
# Python 3.13 and the packages (about 500 MB with every group, measured on Windows; --core for pyserial alone).
#
#   sh Development/setup.sh            # everything: video tools, physics, ruff and mypy
#   sh Development/setup.sh --core     # the core only: the mapper, the Control Room, the robot link
#
# Then: sh Software/Control-Room/start-control-room.sh, and .venv/bin/python Development/check_all.py
# Development/Platforms.md says what each system needs.
cd "$(dirname "$0")/.." || exit 1
if ! command -v uv >/dev/null 2>&1; then
  echo "uv isn't installed. Install it (https://docs.astral.sh/uv/getting-started/installation/),"
  echo "open a new terminal, and run this again."
  exit 1
fi
if [ "$1" = "--core" ]; then
  echo "== Python: the core (uv sync)"
  uv sync || exit 1
else
  echo "== Python: everything (uv sync --all-groups)"
  uv sync --all-groups || exit 1
fi
if command -v npm >/dev/null 2>&1; then
  echo "== JavaScript type checker (npm ci)"
  npm ci || echo "npm ci failed: the JavaScript type check will be skipped until it works."
else
  echo "== Node.js isn't installed: check_all.py will skip the JavaScript checks (optional)."
fi
if git rev-parse --git-dir >/dev/null 2>&1; then
  echo "== Pre-commit hook (git config core.hooksPath Development/hooks)"
  git config core.hooksPath Development/hooks
fi
chmod +x Software/Control-Room/start-control-room.sh Software/Control-Room/Start-Control-Room.command \
  Development/setup.sh Development/hooks/pre-commit 2>/dev/null
echo
echo "Done. Start the Control Room:  sh Software/Control-Room/start-control-room.sh"
echo "Run every check:               .venv/bin/python Development/check_all.py"
