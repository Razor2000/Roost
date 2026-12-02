# 0104: roboBASIC, a shared language: its tools in `Software/Programming/robobasic/`, used by the RoboNova and the RoboZak

| | |
|---|---|
| **Status** | Done 2026-12-02, PC-tested (accepted by the maintainer 2026-12-02, with the check that nothing shared is the RoboNova's) |
| **Opened** | 2026-12-01 |
| **Robots** | Every robot on an MR-C3024-family controller programmed in roboBASIC: the RoboNova and the RoboZak |
| **Area** | Programming (`Software/Programming/`), the move libraries; the RoboNova's `Software/Simulation/moves/` and `Software/roboBasic/` |
| **Issue** | (none yet) |

## The problem

roboBASIC is half shared. `Software/Programming/programs.py` already has a roboBASIC driver
(`"language": "robobasic"` in a robot's `robot.json`): it lists a robot's programs, checks them for
roboBASIC's keywords before compiling, and keeps the record of what's on the robot. But the tools
that **understand the language** are in the RoboNova's folder (`Humanoid/RoboNova1/Software/Simulation/moves/`,
about 1,200 lines):

| Tool | What it does | What ties it to the RoboNova |
|---|---|---|
| `bas_moves.py` | Reads a program's moves into keyframes: a small interpreter (`MOVE`, `SPEED`, `WAIT`, `DELAY`, `GOSUB`, `GOTO`, `FOR`, `IF`) | Loads the RoboNova's `robot.json` by a relative path when imported (its standing pose, servo speed); its labels that end a program; reads files as Latin-1 |
| `gen_bas.py` | Writes a move library as roboBASIC subroutines (`mv_<name>`) and proves they read back the same | The RoboNova's library and its `MoveLibrary.bas` paths |
| `check_program.py` | Checks a program uses only library moves | The RoboNova's library, `Owner-Safe-Start.bas` by default, `build_library.py`'s call graph |
| `make_routines.py` | Builds the course-routines program from `routines.json` | Its paths, its keys and moves |
| `switch_program.py` | Switches an old program over to the library (each identical move routine a `GOSUB mv_` wrapper) | The RoboNova's library |

The RoboZak runs on the same MR-C3024 and needs every one of them: to read its CDs' moves
(proposal 0103), to write its library into programs, and to check them. Copying them into its
folder would make two of each, drifting apart; and its CDs' files are Japanese (Shift-JIS), which
Latin-1 reads wrongly.

## The idea

**One roboBASIC package, `Software/Programming/robobasic/`, that knows the language and nothing about
any one robot,** told everything robot-specific through the robot's `robot.json`:

| Module | From | What changes |
|---|---|---|
| `reader.py` | `bas_moves.py` | `Program(path, robot)`: the standing pose, servo speed and channel count from the robot passed in, not imported; the end labels a setting; the file's encoding found (Latin-1 or Shift-JIS, by trying), or given |
| `writer.py` | `gen_bas.py` | `write(library, out, into=None)`: any robot's library to its `mv_` subroutines, with the round-trip proof |
| `check.py` | `check_program.py` | Any program against any robot's library; the call graph moved here with it |
| `switch.py` | `switch_program.py` | Any program, any library |
| `keywords.py` | `programs.py` | roboBASIC v2.72's keyword list and its compile checks, moved beside the rest (`programs.py` imports it) |
| `rsf.py` | new (0103) | roboScript motions (`.rsf`) read into the same keyframes |

**Stays the robot's:** its templates and programs (`Software/roboBasic/`), its library and how
it's built (`build_library.py`, `design_moves.py`: the RoboNova's own designs), `make_routines.py`
(its course routines), its `robot.json`'s `"programming"` section, which gains `"encoding"` where a
robot's files need one.

**The RoboNova's tools become thin:** each of its scripts keeps its name and command line, and calls
the package with the RoboNova, so `regenerate_all.py`, the checks and the tests run as now.

## Why it's worth it

The RoboZak gets reading, writing and checking roboBASIC the day it needs them (0103, then its
programs), with no copy. Anything learned about roboBASIC (a compiler quirk, a keyword) is fixed
once for both. A third MR-C3024 robot starts with all of it.
The same pattern suits another native language later (an Arduino sketch, the SSC-32's commands):
a package per language, the robot's specifics in its folder.

## What it would change

- **Shared or a robot's?** The language goes to `Software/Programming/robobasic/`; each robot's
  programs, templates, library and its designs stay in its folder, reached through `robot.json`.
- **Generated files:** none changes. The RoboNova's programs regenerated after the move must come
  out **byte for byte** the same (`regenerate_all.py`), its library the same, every test as now.
  Per the memory rule on generators, its uncommitted sources are copied first.
- `Development/check_all.py`, `Software/Filming/make_sessions.py`, `Software/Mapping/test_freshness.py`,
  the RoboNova's tests and `export_sim.py` import the package (or the thin scripts) instead.
- `fingerprint.py`: results that read these tools' code follow them to the new paths without being
  marked out of date by the move alone (or the move is listed as code-only).
- `Software/Programming/README.md` gains the package; `Development/Coding-Standards.md`'s
  "shared or the robot's" gets it as the example.
- Decisions: **0002** (one library, programs generated) unchanged; **0003** (a standard-library
  core) kept: the package is standard library only; **0004** (never reflash) unchanged.
- Proposals: **0096** (native programs made by the Control Room) gets the writer from here;
  **0103** gets its reader from here, instead of moving `bas_moves.py` on its own.
- **Safety:** no hardware, no new moves. The byte-for-byte test is what keeps the RoboNova's
  programs safe.

## How we'd know it works

- The RoboNova's regenerated programs and library identical, byte for byte; every existing test
  passes unchanged (`test_routines.py`, `test_builds.py`, `test_robot_program.py`, `test_probe.py`,
  `test_programs.py`).
- `test_robobasic.py` (new): the reader on a made-up program for a made-up robot (different
  standing pose, 20 channels, a Shift-JIS file), the writer's round trip on a made-up library, the
  checker, and that no module reads any real robot's folder.
- PC-tested. Nothing on the robot changes.

## Other ways

- **Copy the tools into the RoboZak's folder:** quick, but two of each, drifting.
- **Leave them in the RoboNova's folder and import across:** the RoboZak's code would reach into
  another robot's folder, which the project doesn't allow (`robots.py`: an engine never hard-codes
  a robot's path).
- **A full roboBASIC interpreter or compiler:** far more than needed; the native tool compiles,
  and the reader only needs moves.

## Open questions

- Should the move library's own format and its building (`build_library.py`'s generic parts: folding
  sub-steps, aliases) be shared too, or stay the RoboNova's for now?
- Is `Software/Programming/robobasic/` the right home, or `Software/Languages/robobasic/` to make room
  for others?
- Should this come before 0103, so the import is built on it? (Proposed order: 0104, then 0102, then
  0103.)

## The work

Done 2026-12-02 in one batch, PC-tested; the RoboNova's programs and its move library's listing made again byte for byte
the same, and its check's report the same (except which parent move a sub-step names, which changed from run to run
before: now sorted).

1. [x] **`reader.py`** from `bas_moves.py`: `Program(path, robot=setup(robot.json's data))`, the standing pose and the
   servos' top speed from the robot, the end labels and the file's encoding from its optional `"robobasic"` section.
2. [x] **`writer.py`** from `gen_bas.py`: `make(library, robot, only, into_text, header)` and its round trip.
3. [x] **`check.py`** from `check_program.py` and `build_library.py`'s `call_graph`: the body channels, the logic routines
   and a channel that may move alone come in.
4. [x] **`switch.py`** from `switch_program.py`: `use(program, logic, centred channels, library)`.
5. [x] **`keywords.py`** from `programs.py`.
6. [x] The RoboNova's `bas_moves.py`, `gen_bas.py`, `check_program.py` and `switch_program.py` thin, with the same names
   and command lines; `make_sessions.py` and the maker's test use the package, not the RoboNova's folder.
7. [x] **`test_robobasic.py`**: a made-up robot (its own pose and speed, a Shift-JIS file), the writer's round trip, the
   check, and that nothing in the package reads a robot's folder. In `check_all.py`.

`rsf.py` (roboScript motions) is 0103's, built with it.

## Discussion

- 2026-12-01, Claude (asked by the maintainer): opened with the RoboZak's arrival; the maintainer
  asked whether roboBASIC should be a shared language both robots use.
- 2026-12-02, the maintainer: accepted, as part of making sure nothing shared is RoboNova-centred ("everything should
  be an abstraction and the RoboNova only one type"). The open questions taken as the proposal leaned: the home is
  `Software/Programming/robobasic/` (where proposal 0080's maker already is); the move library's building stays the
  RoboNova's for now; this comes before 0103.
