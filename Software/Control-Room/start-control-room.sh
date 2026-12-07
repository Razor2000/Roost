#!/bin/sh
# The Robot Control Room on Linux (and macOS from a terminal): starts serve.py, opens
# http://127.0.0.1:8770/ and restarts the server whenever the project's Python changes
# (watch.py). Ctrl+C stops it; R then Enter restarts the server now, Q then Enter stops it. Optional: a port, e.g.  ./start-control-room.sh 8771
# Windows: Start-Control-Room.bat; macOS from Finder: Start-Control-Room.command.
# Setting up first: Development/Platforms.md.
cd "$(dirname "$0")/../.." || exit 1
if [ ! -x .venv/bin/python ]; then
  echo "The project's Python isn't set up yet. In $(pwd) run:  sh Development/setup.sh"
  echo "(or, with uv installed:  uv sync --all-groups)"
  exit 1
fi
exec .venv/bin/python Software/Control-Room/watch.py "$@"
