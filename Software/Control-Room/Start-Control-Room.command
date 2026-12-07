#!/bin/sh
# The Robot Control Room on macOS: double-click this in Finder. It opens a Terminal window,
# starts serve.py, opens http://127.0.0.1:8770/ in the browser and restarts the server when the
# project's Python changes. R then Enter restarts the server now; Q then Enter, Ctrl+C or
# closing the window stops it.
# The first time, macOS may refuse to open it: right-click it, Open, then Open again.
# Chrome or Edge for the robot link (Safari has no Web Serial): Development/Platforms.md.
cd "$(dirname "$0")" || exit 1
sh ./start-control-room.sh "$@"
status=$?
if [ $status -ne 0 ]; then
  echo
  echo "Stopped (exit code $status). Press Return to close this window."
  read -r _
fi
exit $status
