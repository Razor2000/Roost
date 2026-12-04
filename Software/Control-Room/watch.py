#!/usr/bin/env python3
"""Run serve.py, and restart it whenever the project's Python changes.

    .venv/Scripts/python.exe Software/Control-Room/watch.py            # port 8770, opens the browser
    .venv/Scripts/python.exe Software/Control-Room/watch.py 8771 --no-browser

Or use the run file beside this file: Start-Control-Room.bat (Windows), Start-Control-Room.command
(macOS) or start-control-room.sh (Linux). Ctrl+C stops both. On macOS and Linux the Python is
.venv/bin/python (Development/Platforms.md).

In its window, R restarts serve.py now (when it has hung, or kept something a restart would clear) and Q stops
both: a key by itself on Windows, the letter then Enter on macOS and Linux.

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


def key():
    """The key pressed in this window since the last look, lower case ("" if none, or if it isn't a window with a
    keyboard: started by a program, its input from a file). Windows gives a key as it's pressed; macOS and Linux
    a line once Enter is pressed, so there it's the line's first letter."""
    try:
        if not sys.stdin or not sys.stdin.isatty():
            return ""
        if os.name == "nt":
            import msvcrt
            k = ""
            while msvcrt.kbhit():                       # the last of several; an arrow or F key (two codes) is no letter
                k = msvcrt.getwch()
                if k in (chr(0), chr(224)) and msvcrt.kbhit():
                    msvcrt.getwch()
                    k = ""
            return k.lower()
        import select
        if select.select([sys.stdin], [], [], 0)[0]:
            return sys.stdin.readline().strip()[:1].lower()
    except (OSError, ValueError):
        pass
    return ""


KEYS = "R restarts it now, Q (or Ctrl+C) stops it" + ("" if os.name == "nt" else " (the letter, then Enter)")


def wait(seconds):
    """Wait that long, or until R or Q is pressed in this window: the key ("" if none)."""
    end = time.time() + seconds
    while time.time() < end:
        k = key()
        if k in ("r", "q"):
            return k
        time.sleep(0.1)
    return ""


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
          f"serve.py restarts when it changes. {KEYS}.", flush=True)
    if "--no-browser" not in sys.argv:
        for _ in range(50):                              # wait for it to answer, then open the app
            if not port_free(port):
                webbrowser.open(f"http://127.0.0.1:{port}/")
                break
            time.sleep(0.1)
    try:
        while True:
            pressed = wait(1)
            if pressed == "q":
                print("\nstopping", flush=True)
                break
            now = snapshot(folders)
            changed = changes(seen, now)
            if pressed == "r":
                seen = now
                print(f"\n{time.strftime('%H:%M:%S')} R pressed: restarting serve.py", flush=True)
                stop(proc)
                proc = start(port)
            elif changed:
                time.sleep(0.3)                          # let an editor finish saving
                seen = snapshot(folders)
                print(f"\n{time.strftime('%H:%M:%S')} changed: {', '.join(changed[:5])}"
                      + (f" and {len(changed) - 5} more" if len(changed) > 5 else "") + ": restarting serve.py", flush=True)
                stop(proc)
                proc = start(port)
            elif proc.poll() is not None:
                print(f"\nserve.py stopped (exit code {proc.returncode}): fix the error above and save; "
                      "it starts again on the next change, or when R is pressed.", flush=True)
                pressed = ""
                while not pressed and not changes(seen, snapshot(folders)):
                    pressed = wait(1)
                if pressed == "q":
                    print("\nstopping", flush=True)
                    break
                seen = snapshot(folders)
                print(f"{time.strftime('%H:%M:%S')} {'R pressed' if pressed else 'changed'}: starting serve.py", flush=True)
                proc = start(port)
    except KeyboardInterrupt:
        print("\nstopping", flush=True)
    finally:
        stop(proc)


if __name__ == "__main__":
    main()
