# Windows, macOS and Linux

The project's software is meant to run on all three. This page is the standard for keeping it
that way, how to set up and run it on each system, and what doesn't run everywhere. Written
2026-11-19.

**Status (2026-11-19):**

| System | Status |
|---|---|
| **Windows 11** | **PC-tested:** the development PC; `check_all.py` passes there |
| **macOS** | **Not yet run.** The code follows the rules below, but CI doesn't run on macOS (Decision [0055](Decisions/0055-no-macos-in-ci.md)): Linux stands in for it; the run files are checked for syntax only |
| **Linux** | **Not yet run.** The code follows the rules below and CI runs `check_all.py` on Ubuntu on every push (`.github/workflows/checks.yml`) |

"PC-tested" with no system named means on Windows. On another system, name it:
*PC-tested on Linux (Ubuntu 26.04, 2026-12-01)*.

## What runs where

| Part | Windows | macOS | Linux | Notes |
|---|---|---|---|---|
| The mapper, simulator, experiments (`Software/Mapping/`), the checks | Yes | Yes | Yes | Standard-library Python |
| The Control Room (`serve.py`, `watch.py`) | Yes | Yes | Yes | In **Chrome or Edge**: Safari and Firefox have no Web Serial, so they can't reach a robot (the demo robot works in any) |
| The robot link from the PC (`run_robot.py`) | Yes | Yes | Yes | Needs pyserial (in the core: `uv sync`) on macOS and Linux; port names below |
| Physics (MuJoCo, `Software/Simulation/physics/`) | Yes | Yes | Yes | MuJoCo has wheels for all three |
| The model viewer and simulation player | Yes | Yes | Yes | Web pages, served by `serve.py` |
| **roboBASIC** (compile and download to the RoboNova's MR-C3024) | Yes | **No** | **No** | A 32-bit Windows program. On macOS and Linux the Program tab still regenerates and checks the programs; compile and download them on a Windows PC |
| OpenSCAD (3D models, renders) | Yes | Yes | Yes | Install it (openscad.org, or the system's package manager); scripts find it on the `PATH`, or set `OPENSCAD` |
| The video tools (`Mission/Overview-Video/`) | Yes | Python parts | Python parts | `make_voice.ps1` is PowerShell; ffmpeg must be on the `PATH`. `transcribe.py` keeps its models in `_Not-In-Repo/Tools/whisper-models` (or `WHISPER_MODELS`) |
| ESP32 firmware (add-ons, the Baja King) | Yes | Yes | Yes | The Arduino IDE, as each add-on's README says, or arduino-cli (VS Code's Arduino tasks: [`VS-Code.md`](VS-Code.md)) |

## Setting up

The same three steps on every system: **uv** makes the Python environment from `uv.lock`,
**Node.js** (optional) adds the JavaScript type check, and the setup script does the rest.

| | Windows | macOS | Linux |
|---|---|---|---|
| 1. Install | [uv](https://docs.astral.sh/uv/getting-started/installation/), [Git](https://git-scm.com/), optionally [Node.js LTS](https://nodejs.org/) | uv, Git (Xcode's command-line tools), optionally Node.js LTS | uv, Git, optionally Node.js LTS (the package manager's, or nodejs.org) |
| 2. Set up | Double-click `Development\Setup.bat` | `sh Development/setup.sh` | `sh Development/setup.sh` |
| The project's Python | `.venv\Scripts\python.exe` | `.venv/bin/python` | `.venv/bin/python` |

The setup script runs `uv sync --all-groups` (about 500 MB, measured on Windows; `--core` for the
core alone), `npm ci` if Node.js is there, and turns on the pre-commit hook. It's safe to run
again, after `uv.lock` changes.

**Linux, for the robot link:** add yourself to the group that owns serial ports, then log out
and in: `sudo usermod -aG dialout $USER` (Debian, Ubuntu; `uucp` on Arch and Fedora).

## Running

| To… | Windows | macOS | Linux |
|---|---|---|---|
| **Start the Control Room** | Double-click `Software\Control-Room\Start-Control-Room.bat` | Double-click `Software/Control-Room/Start-Control-Room.command` (the first time: right-click, Open) | `sh Software/Control-Room/start-control-room.sh` |
| Run every check | `.venv\Scripts\python.exe Development\check_all.py` | `.venv/bin/python Development/check_all.py` | as macOS |
| Any script | `.venv\Scripts\python.exe <script>` | `.venv/bin/python <script>` | as macOS |
| The same, anywhere | `uv run python <script>` | `uv run python <script>` | `uv run python <script>` |

**Commands in the READMEs are written for Windows** (the development PC):
`.venv/Scripts/python.exe`. On macOS and Linux read it as `.venv/bin/python`, or use
`uv run python`. Everything else in the commands is the same.

**Serial port names** (`run_robot.py --port`, and what Chrome's port picker shows):

| System | Bluetooth (the RoboNova's module) | USB serial |
|---|---|---|
| Windows | `COM5` (Device Manager, Ports) | `COM3`, ... |
| macOS | `/dev/cu.<device name>` after pairing | `/dev/cu.usbserial-...`, `/dev/cu.usbmodem...` |
| Linux | `/dev/rfcomm0` after `sudo rfcomm bind 0 <address>` | `/dev/ttyUSB0`, `/dev/ttyACM0` |

## The standard

For everyone changing the code. `check_all.py` ("Runs on Windows, macOS and Linux", and the
link check) enforces the rules marked **checked** on any system; CI runs it on Windows and Linux.

1. **Paths are built, never typed.** `os.path.join` from the script's own folder (`HERE`,
   `REPO`), never the current directory, a drive letter or a backslash. A tool kept outside the
   repository is found on the `PATH` (`shutil.which`) or through an environment variable, with a
   clear message when it's missing. Drive letters in Python: **checked**.
2. **Case is exact.** Windows and macOS find `readme.md` for `README.md`; Linux doesn't. Links,
   imports and file names in code match the file's case. Links: **checked**.
3. **File names every system can hold:** none of `< > : " | ? * \`, no trailing space or dot,
   no `CON`, `PRN`, `AUX`, `NUL`, `COM1`-`9`, `LPT1`-`9`, and no two names differing only in
   case. **Checked.**
4. **Text files say their encoding** (`open(..., encoding="utf-8")`): Windows' default isn't
   UTF-8. **Line endings are fixed by `.gitattributes`:** LF everywhere, except CRLF for
   roboBASIC (`.bas`), `.bat`, `.cmd` and `.ps1`; `.sh` and `.command` are always LF.
   Shell run files' endings, and the CRLF types': **checked**. A search-and-replace across
   files must skip binaries: Git Bash's `sed -i` rewrites in text mode and strips every CR,
   so filter the list with `grep -lI` first (or use `sed -b -i`); images and videos left
   broken by it: **checked**.
5. **Run Python with `sys.executable`**, never `python` or `python3` by name; subprocesses
   take a list of arguments, never `shell=True`.
6. **A difference between systems is one `os.name == "nt"` branch, with both sides written**
   and a comment saying why: stopping a process tree (`taskkill` on Windows, `terminate()`
   elsewhere: `watch.py`, `serve.py`), the serial fallback without pyserial (`run_robot.py`).
7. **Anything people start by double-clicking has a run file for each system**, beside what it
   runs:
   - `Name.bat` for Windows (CRLF)
   - `Name.command` for macOS (Finder runs it in Terminal), which calls the `.sh`
   - `name.sh` for Linux: POSIX `sh` (not bash), starting `#!/bin/sh`, LF, executable in git.
     **Checked** (once committed): fix with `git update-index --chmod=+x <file>`.

   Each `cd`s from its own location, checks that `.venv` is there and says how to set up if
   not, and passes its arguments on. Run files never download or install anything; only the
   setup scripts do, and they say so first.
8. **Web pages work in Chrome and Edge on every system**, and say so when a browser lacks
   something (Web Serial: `Coding-Standards.md` section 5).
9. **Windows-only tools stay optional.** roboBASIC is the RoboNova's compiler and runs only on
   Windows; everything around it (regenerating, checking, recording what's on the robot) works
   without it and says when it's missing.
10. **Say which system it was tested on**, when it isn't Windows (above).

## Files

| File | What |
|---|---|
| [`Setup.bat`](Setup.bat), [`setup.sh`](setup.sh) | Set up a clone: Windows; macOS and Linux |
| [`../Software/Control-Room/Start-Control-Room.bat`](../Software/Control-Room/Start-Control-Room.bat), [`.command`](../Software/Control-Room/Start-Control-Room.command), [`start-control-room.sh`](../Software/Control-Room/start-control-room.sh) | Start the Control Room: Windows, macOS, Linux |
| [`../.gitattributes`](../.gitattributes) | Line endings per file type |
| [`../.github/workflows/checks.yml`](../.github/workflows/checks.yml) | CI: `check_all.py` on Windows and Linux (not macOS: Decision 0055) |
| [`../.vscode/`](../.vscode/) | The VS Code tasks pick `.venv\Scripts` on Windows and `.venv/bin` elsewhere ([`VS-Code.md`](VS-Code.md)) |
