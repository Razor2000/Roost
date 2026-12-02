#!/usr/bin/env python3
"""Run serve.py, and restart it whenever the project's Python changes.

    .venv/Scripts/python.exe Software/Control-Room/watch.py            # port 8770, opens the browser
    .venv/Scripts/python.exe Software/Control-Room/watch.py 8771 --no-browser

Or use the run file beside this file: Start-Control-Room.bat (Windows), Start-Control-Room.command
(macOS) or start-control-room.sh (Linux). Ctrl+C stops both. On macOS and Linux the Python is
.venv/bin/python (Development/Platforms.md).

Only Python needs a restart: the pages, scripts and data are read fresh on every request
(serve.py sends them no-cache), so after changing those just reload the page. Watched: every
.py file under Software/ and in each robot's folder (Humanoid/RoboNova1/, Arm/Moveo/, ...), checked
once a second. Standard library only.
"""

import contextlib
import os
import socket
import subprocess
import sys
import time
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
SKIP = {"__pycache__", ".venv", ".git", "node_modules", ".mypy_cache", ".ruff_cache", "out", "data", "Install", "Media"}


def watched_folders():
    """Software/ and every robot's folder (<Kind>/<Name>/ with a robot.json, as Software/robots.py
    finds them)."""
    tops = [os.path.join(REPO, "Software")]
    for kind in sorted(os.listdir(REPO)):
        if kind.startswith((".", "_")) or not os.path.isdir(os.path.join(REPO, kind)):
            continue
        tops += [os.path.join(REPO, kind, n) for n in sorted(os.listdir(os.path.join(REPO, kind)))
                 if os.path.isfile(os.path.join(REPO, kind, n, "robot.json"))]
    return tops


def snapshot(folders):
    """{path: modified time} of every .py file in the folders."""
    out = {}
    for top in folders:
        for root, dirs, files in os.walk(top):
            dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
            for f in files:
                if f.endswith(".py"):
                    p = os.path.join(root, f)
                    with contextlib.suppress(OSError):      # deleted while looking
                        out[p] = os.path.getmtime(p)
    return out


def changes(before, after):
    """The files added, removed or changed between two snapshots (relative to the repository)."""
    names = {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}
    return sorted(os.path.relpath(p, REPO) for p in names)


def port_free(port):
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) != 0


def start(port):
    return subprocess.Popen([sys.executable, os.path.join(HERE, "serve.py"), str(port)], cwd=REPO)


def stop(proc):
    if proc.poll() is not None:
        return
    if os.name == "nt":            # the venv's python.exe starts the real one as a child: stop both
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
    else:
        proc.terminate()
    try:
        proc.wait(5)
    except subprocess.TimeoutExpired:
        proc.kill()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    port = int(args[0]) if args else 8770
    if not port_free(port):
        sys.exit(f"Port {port} is already in use: is serve.py running somewhere else (another window, "
                 f"or a Claude Code preview)? Stop it, or give another port: watch.py {port + 1}")
    folders = watched_folders()
    seen = snapshot(folders)
    proc = start(port)
    print(f"Watching the Python in {', '.join(os.path.relpath(f, REPO) for f in folders)}: "
          "serve.py restarts when it changes. Ctrl+C to stop.", flush=True)
    if "--no-browser" not in sys.argv:
        for _ in range(50):                              # wait for it to answer, then open the app
            if not port_free(port):
                webbrowser.open(f"http://127.0.0.1:{port}/")
                break
            time.sleep(0.1)
    try:
        while True:
            time.sleep(1)
            now = snapshot(folders)
            changed = changes(seen, now)
            if changed:
                time.sleep(0.3)                          # let an editor finish saving
                seen = snapshot(folders)
                print(f"\n{time.strftime('%H:%M:%S')} changed: {', '.join(changed[:5])}"
                      + (f" and {len(changed) - 5} more" if len(changed) > 5 else "") + ": restarting serve.py", flush=True)
                stop(proc)
                proc = start(port)
            elif proc.poll() is not None:
                print(f"\nserve.py stopped (exit code {proc.returncode}): fix the error above and save; "
                      "it starts again on the next change.", flush=True)
                while not changes(seen, snapshot(folders)):
                    time.sleep(1)
                seen = snapshot(folders)
                print(f"{time.strftime('%H:%M:%S')} changed: starting serve.py", flush=True)
                proc = start(port)
    except KeyboardInterrupt:
        print("\nstopping", flush=True)
    finally:
        stop(proc)


if __name__ == "__main__":
    main()
