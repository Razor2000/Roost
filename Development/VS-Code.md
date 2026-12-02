# Working in Visual Studio Code

How to use VS Code with this project: open it, run and debug its Python and its web pages,
run the checks, and compile and upload the ESP32 firmware. Written 2026-11-19. Everything here also works without VS Code (the
commands are in [`README.md`](README.md) and [`Testing.md`](Testing.md)); the editor just puts
them on keys.

The settings live in [`.vscode/`](../.vscode/) at the top of the repository (plain JSON, so
`check_all.py` can parse them; that's why they have no comments: this note is their
explanation). Personal preferences (theme, font, format on save) go in your own user
settings, not there.

## Opening the project

1. **Set the project up first** ([`README.md`](README.md), *Setting up*): `uv sync --all-groups`
   makes `.venv`; `npm ci` for the JavaScript check.
2. **File > Open Folder… `D:\Robots`** (the top, not a subfolder: every path in the settings
   starts there).
3. **Install the recommended extensions** when VS Code offers them
   (`.vscode/extensions.json`), or from the Extensions view's *Recommended* list:

   | Extension | For |
   |---|---|
   | Python, Python Debugger (Microsoft) | Running and debugging the Python; picks up `.venv` |
   | Ruff | Lint as you type, with `pyproject.toml`'s rules: what `check_all.py` will say |
   | Mypy Type Checker | Types in `Software/Mapping/rnmap` (the files `pyproject.toml` names) |
   | EditorConfig | VS Code doesn't read `.editorconfig` on its own: this makes it keep indents, line endings and **roboBASIC's Latin-1 and CRLF** |

   The JavaScript needs no extension: VS Code reads `jsconfig.json` itself.
4. **Check the Python** in the status bar (bottom right) says `.venv`. If it doesn't:
   *Python: Select Interpreter* > `.venv\Scripts\python.exe` (on macOS and Linux:
   `.venv/bin/python`; the tasks pick the right one on each system: [`Platforms.md`](Platforms.md)).

`D:\Robots` holds more than the project (`_Not-In-Repo/`, each robot's `Third-Party/` and
`Private/`, the videos). The settings keep those out of **search**, the file watcher and
Python's analysis, so searches find only the project; they're still in the Explorer, so you
can open them.

## Running and debugging (F5)

Open **Run and Debug** (Ctrl+Shift+D), choose a configuration, press **F5**. Breakpoints:
click left of a line number. F10 steps over, F11 steps in, Shift+F5 stops, Ctrl+Shift+F5
restarts.

| Configuration | What it does |
|---|---|
| **Python: this file** | Runs the open file under the debugger, from its own folder. Use it for any script, and for **any test**: the tests are plain scripts (`test_*.py`, printing PASS/FAIL), so open one and press F5 to stop inside a failing check |
| **Python: this file, with arguments** | The same, asking for the arguments first (e.g. `--variant current --seed 3`) |
| **Control Room: serve.py (debug the server)** | The Robot Control Room's server on http://127.0.0.1:8770/, with breakpoints in `serve.py` and what it calls (`batch.py`, `programs.py`, `replay.py`). It doesn't restart on changes: Ctrl+Shift+F5 does |
| **Control Room: open in Chrome** | The same in Chrome, for macOS and Linux (or Windows) |
| **Control Room: open in Edge (debug the JavaScript)** | Opens the app in a separate Edge window that VS Code is attached to: breakpoints in `Software/Control-Room/js/*.js` (and the other pages' scripts) stop there, and the console shows in VS Code. Needs the server running (the configuration above, or the task below) |
| **Control Room: server and browser** | Both at once, stopped together: for a bug that crosses from the page to the server |
| **Mapping: simulator run (run_sim.py)** | One simulated mapping run, asking for the variant (`run_sim.py --list` names them); the picture and log land in `Software/Mapping/out/` |
| **Mapping: robot link with a simulated robot** | `run_robot.py --sim`: the link's whole loop with a pretend robot speaking the real protocol. No hardware |
| **Mapping: the real robot** | `run_robot.py --port COMn`. **This moves the robot:** [`Testing.md`](Testing.md)'s checklist first (robot safe, the IR remote's all-off in hand). Pausing at a breakpoint stops the next move being sent (one already sent finishes); the robot stands where it is |
| **Checks: check_all.py --quick** | The checks under the debugger, to see why one fails |

Long simulations aren't run from here: experiments are **scheduled**, and the maintainer
starts the queue (Decision 0019; the *Schedule an experiment* task below). A single
`run_sim.py` run, as above, is fine.

**Web Serial and the camera** (connecting to a real robot from the page) work in the Edge
window VS Code opens, as in any Edge; the browser asks for the port each time, since that
window has its own profile.

## Tasks (Terminal > Run Task…)

| Task | What |
|---|---|
| **Check all** (Ctrl+Shift+B) | `check_all.py`: every check, about a minute. Must pass before a change is done |
| **Check all (quick)** | `--quick`, while you work |
| **Control Room (serve.py, restarts on change)** | `watch.py`: the server, restarted when any Python changes (like `Start-Control-Room.bat`). Then open http://127.0.0.1:8770/ yourself or with the Edge configuration. Not under the debugger: for breakpoints in the server, use its configuration instead. Stop it with the bin icon in the terminal |
| **Regenerate RoboNova programs** | `regenerate_all.py`, after changing a roboBASIC template or a move |
| **Ruff (lint)** | The whole project's lint findings in the Problems view (click one to jump to it) |
| **JavaScript type check** | `npm run typecheck`, findings in the Problems view |
| **Schedule an experiment** | `batch.py schedule <name> --note "why"`: adds it to the queue, runs nothing. Start it from the Control Room's Experiments tab |

Only one server can have port 8770: stop the task before starting the server's debug
configuration, or the other way round (`watch.py` says so if the port is taken).

## Arduino firmware (the ESP32 sketches)

The add-ons' test sketches and the Baja King's driver are Arduino sketches (`.ino`, each in a
`firmware/<name>/` folder of its own). The Arduino IDE still works as each sketch's opening
comment says; these tasks do the same from VS Code with **arduino-cli** (Arduino's own command
line, the engine inside the IDE). Added 2026-11-24, **not yet tried**: arduino-cli wasn't
installed on this PC when they were written.

**Once per PC:**
1. **Install arduino-cli** (about 30 MB): `winget install ArduinoSA.CLI` on Windows,
   `brew install arduino-cli` on macOS, or the install script on
   https://arduino.github.io/arduino-cli/ (Linux). Restart VS Code so it's on the `PATH`.
2. **Run the task *Arduino: set up (ESP32 boards and libraries)*.** It adds Espressif's
   board index, installs the `esp32` board package (**large: well over a gigabyte** with its
   compilers, so on Wi-Fi), then the libraries the sketches name. One isn't in Arduino's
   Library Manager and is installed by hand: **SCServo** for `bus_servo_test`, as the Mk II
   bus servos' README says.

**Each sketch's board** is in a `sketch.yaml` beside it (`default_fqbn`): `esp32:esp32:esp32`
(ESP32 Dev Module) for the Baja King, `esp32:esp32:XIAO_ESP32S3` for the RoboNova's add-ons.
That's arduino-cli's own per-sketch file; the IDE ignores it and uses the board chosen in its
menu. A new sketch gets one too.

| Task | What |
|---|---|
| **Arduino: compile this sketch** | Compiles the open `.ino` (its folder) for its board. Errors go to the Problems view; click one to jump to the line |
| **Arduino: upload this sketch** | Compiles, then uploads over USB, asking for the port. **The sketch starts at once:** set up first as its opening comment says (one servo on a current-limited bench supply, the robot lying down, the car on a stand) |
| **Arduino: serial monitor** | The board's USB serial at 115200 baud (every sketch here uses it), asking for the port. Type a command (`s`, `r`, `m`…) and Enter. Close it before uploading: only one program can have the port |
| **Arduino: list boards and ports** | What's plugged in, and its port (COM7, `/dev/ttyACM0`…) |

`.ino` files open as C++ (syntax colouring, bracket matching). Full C++ completion needs
Microsoft's C/C++ extension and the board's include paths; it isn't set up, since the
compile task already reports every error.

## Also worth knowing

- **Source Control view:** commits from VS Code run the pre-commit hook too (once
  `git config core.hooksPath Development/hooks` is set; [`README.md`](README.md)).
  `.gitignore` is an allow-list, so files outside the project never appear as changes.
- **Generated files** (roboBASIC programs, the simulation's outputs) are never edited by
  hand: change the source and run the *Regenerate* task. Each robot's `CLAUDE.md` says which
  files are generated.
- **roboBASIC files** open as plain text in Latin-1 with CRLF (EditorConfig); compiling and
  uploading stay in roboBASIC v2.72 (the Control Room's Program tab can open it).
- **Markdown:** Ctrl+Shift+V previews a README with its links working, the quickest way to
  check a doc before `check_all.py`'s link check.
- **Ruler lines** at 100 (`.editorconfig`'s line length) and 120 (ruff's limit).
