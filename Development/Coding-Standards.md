# Coding standards

How code, data and docs are written in this project. They apply to everyone who changes it,
people and AI assistants alike (`../CLAUDE.md` points Claude Code here). Most of these rules
come from something that went wrong once; the reason is given so they can be judged, not
just obeyed.

Written 2026-11-14. Change them by agreement, in the same commit as the code they affect.

## 1. Principles

1. **Safety first: a robot can hurt itself, and a bit of you.**
   - Every move the robot makes comes from the **move library**, checked by the balance
     check (section 4).
   - Nothing moves until it's asked to: servos start off, or hold where they are.
   - Every program has an **all-off**: the IR remote's Power key, or Esc on the PC pages.
2. **Robot facts live in data, not code.** Channel numbers, sizes, move distances and limits
   go in profiles and JSON (`Software/Mapping/robots/`, `joint_map.csv`, `moves.json`), so
   the same code serves the RoboNova, the arms and the spider.
3. **Generated means generated.** A generated file is never edited by hand; change its
   source and regenerate (section 3).
4. **Say what's been tested, and how.** Every status line says *PC-tested*, *simulated* or
   *robot-tested* (`Testing.md`). Nothing is described as working on the robot until it
   has been.
5. **Code that teaches.** This is an educational project: someone should be able to open any
   file and learn how it works, not only use it. So code is **well commented, for a learner**
   (below, "Comments that teach"), and every Control Room page has a **How does this work?**
   button listing what's clever about it, with links to read more (Decision 0029).
7. **Every diagram has a key** (the maintainer, 2026-11-26). A drawing, map, chart or 3D view, on
   a page or in the docs (an SVG too), says what each mark, colour and line means, beside it.
   - **Only the marks it has:** a key that lists things not drawn sends people looking for them.
   - **Made by the code that draws it:** on a page, the key comes from the same module as the
     drawing, so they can't disagree (`bodyKey` beside `drawBody` in
     `Software/Control-Room/Robot-Probe/outlines.js`).
   - **In the drawing's own words:** "a servo turning toward or away from you", not "a pitch
     joint out of the view plane" alone.
   - **How:** on a page, `Software/Control-Room/key.js` (`DiagramKey.html(items)`) lays the key
     out the same everywhere; a picture recorded to video (the simulation player) paints its key
     into the frame; an SVG in the docs holds its own, in a `<g class="diagram-key">`, which
     `check_all.py` ("Every diagram has a key") looks for in every SVG but a logo.
8. **Runs anywhere, offline.** Standard-library Python for the core; single-file web pages
   with no libraries or CDNs. A clone of the repository should run without installing
   anything except Python, on **Windows, macOS and Linux** (section 10).

### Comments that teach

Written for someone who knows a little programming but not this project, robots or the browser
APIs it uses. More than most projects would have, on purpose (Decision 0029).

| Where | What to write |
|---|---|
| **The top of every file** | What it's for, how it's used or run (an example command), and where it fits: what calls it, what it reads and writes. Python: the module docstring. JavaScript: comment lines under `// @ts-check`. HTML: a `<!-- -->` block at the top. roboBASIC: the header comment (section 3) |
| **Every function and class** | What it does, its inputs and output (with units), and anything surprising about calling it. Python: a docstring; JavaScript: JSDoc (`/** */`), which the type checker reads too |
| **Each clever part** | How it works and why it's done this way: a protocol, a parser, an algorithm, a browser API (Web Serial, the camera, Pyodide, a service worker), a formula. Link to where to read more (MDN, the Python docs, the paper, the manual) |
| **Numbers** | Where they came from: measured, the manual (with the page), simulated, or a guess (section 7) |
| **Each step of a long function** | A short comment before each step, so the function reads as a list of what it does |
| **Not** | Restating the line (`i += 1  # add one to i`), or history ("changed on Tuesday": that's the changelog's job) |

Comments are kept true: change the comment in the same change as the code it describes.

## 2. Python

| Rule | Why |
|---|---|
| **Python 3.13**, in the project's `.venv`, kept exact by **uv** (`uv sync --all-groups`, `uv.lock`); dependencies in `pyproject.toml` groups | One environment, the same results, everywhere |
| **ruff must pass** (`pyproject.toml` `[tool.ruff]`): pyflakes, pycodestyle, bugbear, pyupgrade, simplify. Two accepted styles are listed there with why | Catches likely bugs and old syntax before review |
| **Type hints, checked by mypy**, starting with the mapping core (`rnmap/`, function bodies checked; `profile.py` fully annotated). New and changed functions there get annotations | The core is shared with the browser: its types are its contract |
| **The core is standard library only:** `Software/Mapping/rnmap/`, `Humanoid/RoboNova1/Simulation/moves/`, the generators and tests | So it runs anywhere, and in the browser via Pyodide (`Software/Control-Room/`) |
| Optional extras (pyserial, piper-tts) only **outside the core**, imported where used, with a fallback or a clear message when missing | `run_robot.py` works without pyserial |
| `rnmap/` has **no file, screen or network access**: callers pass data in, get data out | It's shared with the Control Room |
| Every script starts with a **docstring: what it does and how to run it**, with an example command | The docstring is the manual |
| Command-line options with `argparse`; paths built from the script's own folder (`HERE`, `REPO`), never the current directory | Scripts run from anywhere |
| Run scripts with `-I` (isolated) where they don't need the venv's extras | Files lying around can't hijack imports |
| 4-space indents, lines up to about 120 characters, `snake_case` names, constants in `CAPS` | Matches the existing code |
| A file past about 1,000 lines (`serve.py`, `batch.py`) is split by job the next time it's changed for another reason, not in a pass of its own | A long file is hard to change safely; a split alone risks more than it saves |
| Paths printed for people: tolerate other drives (`os.path.relpath` fails across drives on Windows) | A real bug, fixed in `gen_bas.py` |
| No secrets, personal names, emails or home details in code, data or comments | The repository is public |

## 3. roboBASIC (MR-C3024, roboBASIC v2.72)

| Rule | Why |
|---|---|
| **One operation per line.** `V = A + B` is fine; nothing with brackets or several operators | roboBASIC works strictly left to right, with no brackets |
| **No reserved words as variable names**, even short everyday ones. `Tilt` and `Pos` both failed to compile; use `TiltVal`, `PosNow`. The keyword list: `C:\Program Files (x86)\roboBASIC v2.72\mrc3000e.cmd` | The compiler rejects them with only a line number |
| Labels: letters, digits, `_`; library moves are `mv_<name>`, up to 21 characters (compiled fine) | |
| **At most 5 GOSUB levels** deep | The controller's limit |
| **Settings as `CONST` at the top**, commented, with this robot's value: `HAS_TILT`, `SENSOR`, `PAN_CH` | One place to change per robot |
| `GETMOTORSET` (read where the servos are) **before** `MOTOR` (switch them on) | Otherwise servos jump to a pose at power-up |
| The IR **Power key (16) switches all servos off**, in every program | The physical emergency stop |
| Serial: `ERX`/`ETX` at 4800 baud (the Bluetooth module's setting). The MR-C3024 has no `RX`/`TX` | Only ERX/ETX are programmable |
| **The dart trigger (ch 16) is never in a library move**; only the program sets it, knowing whether the dart launcher is loaded | Safety |
| Channels 5 and 23 (hip yaw) are held at 100 by every library move | SwivelHips |
| Files: CRLF line endings, Latin-1, a header comment saying what it is, how it's used, and whether it's generated | Matches roboBASIC's own files |

**Generated programs** (`Humanoid/RoboNova1/Software/roboBasic/regenerate_all.py` makes them all):

| Program | Edit this instead |
|---|---|
| `MoveLibrary.bas` | `Humanoid/RoboNova1/Simulation/moves/library/moves.json` (via `build_library.py`, `walk_styles.json`, `dances.json`) |
| `Mapping-Robot.bas`, `Calibration.bas`, `Owner-Safe-Start.bas` | `<Name>.template.bas` and its move list `<Name>.template.moves.txt` |
| `Routines.bas` | `Humanoid/RoboNova1/Simulation/moves/routines.json` |
| `Humanoid/RoboNova1/Programs/current/Get-It-Working.bas` | `make_probe.py` |

After changing a source, run `regenerate_all.py`, then the checks (`Testing.md`).

## 4. The move library

- **Add or change moves in their source:**
  - `build_library.py` (moves from the frozen source program, calibration and yaw moves)
  - `walk_styles.json`
  - `dances.json`

  Never edit `moves.json` frames by hand: it's rebuilt.
- **Each move carries its balance-check result.**
  - A move the check flags (`TIPS`, `check`) is `needs review` until it has been tested on
    the robot, held.
  - Set `status: robot-tested` and the date in `robot_tested` only after a real test; that,
    and `notes`, are kept across rebuilds.
- **Floor moves** (rolls, push-ups, get-ups) aren't balance-checked. Test them on a soft mat.
- **Programs call moves only as `GOSUB mv_<name>`.** `check_program.py` enforces it.

## 5. Web pages

- **Static files, served, no build** (Decision 0022). Pages are plain HTML, CSS and JavaScript
  modules, run as written. They run from `serve.py` on the PC, or from any static `https` host
  (GitHub Pages or a CDN; Web Serial and the camera need `https`). Opening a page from disk isn't
  supported. On a hosted copy, a feature that needs `serve.py` (saving to the project, the
  programs, the experiments) says so.
- **Works offline after the first visit:** the service worker caches every file it fetches.
- **Third-party code is rare and pinned.** Each piece is pinned to an exact version and comes from one named source
  (vendored, or its official CDN), is in `THIRD-PARTY.md`, is cached for offline use, and its
  addition is noted in the changelog. So far only **Pyodide** (Python in the browser, from jsDelivr), so the browser
  runs the same `rnmap` code as the PC. Nothing else is loaded from outside: no fonts, analytics or
  trackers.
- **Chrome and Edge first** (Web Serial). Say clearly when a feature isn't available.
- **Works at phone width.** Check it at 375 px.
- **A demo mode** for anything that talks to hardware, so it can be tried and tested without
  the robot.
- `localStorage` only for conveniences, inside `try`, and the page works without it.
- **Hardware controls:** a visible all-off (and Esc). Nothing moves on page load.
- **Typed JavaScript, no build:** `.js` files start with `// @ts-check`, with JSDoc types where
  the checker needs them, and are listed in `jsconfig.json`; TypeScript checks them
  (`npm run typecheck`, in `check_all.py`). Nothing is compiled: the files run as written.
  Inline scripts in HTML can't be checked, so new code goes in `.js` files.

### How every page behaves

What someone using a page can count on, on every page and tab. Write new ones this way from the start.

- **A choice more than one tab uses lives in `Software/Control-Room/js/state.js`** (proposal 0075,
  Decision 0048): read with `state.get()`, changed with `state.set`, heard with `state.on`. No hidden
  pickers, no fake `change` events, no hand-made events for a choice (`test_state.mjs` fails on them);
  a menu showing a choice is its view (`pickerOf`).
- **Waiting is shown.** Anything that takes time (loading Python, a file, the robot's reply, the
  server, a simulation) goes through `waitFor` (`Software/Control-Room/js/util.js`): a spinner and what
  it's waiting for in the top bar after 200 ms, and a loading note where the result will appear
  (`loadingHTML`, `loadFrame`).
- **A button can't be pressed twice.** A button that starts something taking time (a request to
  the server, the robot's reply, Python) is wired with `onPress` (or `press`) in
  `Software/Control-Room/js/util.js`: from the press until its work is done it shows a spinner
  and ignores presses, so a second click never sends a second request. When the result takes
  longer to show than the request (the Experiments page's Start: the runner takes a moment to
  write its status), the page shows that in-between state ("Starting…") and keeps the button
  disabled until it's over. **Stop buttons are the exception:** they are never made busy, so
  they always work.
- **A control that can't work now is disabled, and says why**, beside it and in its tooltip
  (e.g. "Connect first", "Exploring: press ■ Stop first"). A press never only logs an error. Its
  state follows what it depends on (the link, exploring, `serve.py`), in one place per page
  (the Control Room: `js/remote.js` `updateButtons`).
- **Stop buttons are never disabled.** ALL OFF (LAND for a flying robot) and Esc always work.
- **Everything that starts has a stop:** Connect / Disconnect, Start / ■ Stop, Ping / ■ Stop ping,
  a player's ■ Stop.
- **One command to the robot at a time.** A press while a move is running is ignored, never
  queued or overlapped.
- **What a session depends on is locked while connected** (the robot, arena, stage, port and
  baud), and unlocked on Disconnect.
- **A feature that isn't available says so, and why:** no Web Serial, no `serve.py`, a robot
  that doesn't map, a move with no keyframes.
- **The robot's problems are seen where you're looking.** No reply, fallen, blocked or a low battery
  shows on the tab in use (a banner or the state box), not only as a line in the log.
- **Ask before what can't be undone, and only then.** Replacing a project file, forgetting a
  kept edit, clearing a route or setting off a large batch asks first, saying what will be lost.
  Ordinary actions don't ask, so the questions that do appear get read.
- **Choices survive a reload:** the tab, robot, arena, link and filters come back as they were
  (`localStorage`, as a convenience: above). Nothing that moves the robot restarts by itself.
- **Status words are exact on screen too** (`../CLAUDE.md`): "simulated", "demo",
  "robot-tested (date)". A simulated or demo number is labelled as one, never shown as the robot's.
- **Everything works from the keyboard.** Every control, and every clickable row, can be reached
  with Tab and pressed with Enter. The robot's move keys and Esc work unless you're typing in a field.
- **No layout jumps.** What appears later (a reason, a spinner, a result) has its space kept, so
  a button never moves under the pointer.
- **Readable in light and dark** (the system setting), with nothing shown by colour alone: the
  connected dot also says "connected", a failed result also says "falls".
- **Long lists stay fast:** a table of hundreds of rows shows them in pages (*Show more*), so the
  page never freezes.

Where the Control Room doesn't meet these yet is listed in [NEXT-STEPS.md](../NEXT-STEPS.md).

## 6. Data files

- **JSON**, 2-space indent, UTF-8. A file that people edit starts with an `"about"` field
  saying what it is and how it's used (see `walk_styles.json`, `storyboard.json`).
- **Hand-edited JSON may have comments**, `// like this` (and `/* */`), to explain its settings
  as code comments do: why a value is what it is, its units, where it was measured (Decision 0029).
  - Read such files with `Software/jsonc.py` (`jsonc.load(path)`) in Python and
    `Software/Control-Room/js/jsonc.js` (`fetchJsonc`, `parseJsonc`) in the browser, never plain
    `json.load` or `.json()`.
  - **Never in a file a program writes** (results, `moves.json`, the `index.json` files, wiring,
    `compiled.json`, experiments): writing it again would lose them. `check_all.py` lists the
    files that may have them (`COMMENTS_OK`) and fails on any other.
  - Otherwise strict JSON: no trailing commas, no single quotes.
- **Units in names or the about text:** `_m`, `_cm`, `_mm`, `_deg`, `_s`, `_ms`. Servo values
  are roboBASIC numbers (100 = centre).
- **Generated data** (`out/`, `Humanoid/RoboNova1/Simulation/player/data/`) and **big media**
  (`Media/Video/`) stay out of git (`.gitignore`).
- **A video in git** is made smaller first, one way for all: 720p, H.264, no sound (the command:
  `Media/README.md`, "Videos"); its original, with its sound, stays in a `Private/` folder.

## 7. Documentation

- **Every folder has a `README.md`:**
  - what's in it
  - a **status line with a date**, saying what's tested and how
  - how to use it.
- **Plain British English, short sentences.** Tables for comparisons, numbered lists for
  steps. Explain a term the first time it appears.
- **Numbers say where they came from:** measured, from the manual, simulated (with the
  command), or a guess (say so).
- **Links are relative**, and checked by `Development/check_all.py`.
- **Anything to wire or build gets a drawing**, next to its README: what the finished part
  looks like (plugs, wire colours, where each part sits), not only the schematic. Make it an
  SVG with its own white background, so it reads in light and dark viewers. Say if it's an
  estimate. Example: `Humanoid/RoboNova1/Addons/Voltage-Monitor/lead.svg`.
- **When code changes behaviour, update its README in the same change**, and
  `NEXT-STEPS.md` if it changes what's next.

## 8. Third-party material and licences

- **Note anything not written here** in `THIRD-PARTY.md`: what it is, where from, and its
  licence.
- **Check the licence before using media in anything public.**
  - Music and voices need their credits; the overview video has a credits roll.
  - Some voice models are "All Rights Reserved": check first (`Mission/Overview-Video/`).
- **Hitec's own material** (manuals, photos, template routines) is credited and not
  presented as ours.

## 9. Files and changes

- **Deleting:** move to the Recycle Bin rather than deleting permanently.
- **Commits:** small and focused, with a message saying what changed and why. Generated
  files go in the same commit as their source.
- **No firmware reflashing** of the MR-C3024 (it runs 2.7, which works; a failed flash
  could brick it).

## 10. Windows, macOS and Linux

The software runs on all three: paths built from `REPO`, never typed; exact case; file names
every system can hold; explicit encodings; `sys.executable`; one `os.name` branch with both
sides where systems differ; a run file for each system (`.bat`, `.command`, `.sh`). The rules,
the setup and run commands for each system, and what doesn't run everywhere (roboBASIC):
[`Platforms.md`](Platforms.md). `check_all.py` checks what it can, and CI runs it on all three.
