# 0060: A robot's programs one folder deep, and its folder as simple as it can be

| | |
|---|---|
| **Status** | Done 2026-12-02, PC-tested (accepted by the maintainer 2026-12-01, before the first commit: `NEXT-STEPS.md` phase 0; with 0096, every variant's programs in git; Decision 0051, accepted 2026-12-02) |
| **Opened** | 2026-11-26 |
| **Robots** | Any (the RoboNova first) |
| **Area** | A robot's folder, programming, the project |
| **Issue** | — |

## The problem

The programs you download onto a robot to do its first stages are buried, and not even in one
place. On the RoboNova, `Zero-Check.bas` is three folders deep
(`Humanoid/RoboNova1/Software/roboBasic/`), next to its templates, move lists, `.obj` files, the
2009 programs and the scripts that make them. `Probe.bas`, which Bring-up (stage 1) needs first, is
in a different folder (`Software/Robot-Probe/`). It stayed there when Decision 0028 moved the
probe's page into the Control Room. Someone opening a program in roboBASIC (File, Open) has to know
both places and pick the right file out of about 40. The same layout would repeat for every robot
added after the RoboNova. The maintainer (2026-11-26): the native programs needed for the first
steps should be in the robot's folder itself, or one folder deep at most.

## The idea

**Every robot has one `Programs/` folder at the top of its folder** (`Humanoid/RoboNova1/Programs/`).
It holds only the programs you put on the robot, in its own language, ready to download, with
whatever its tool makes from them (roboBASIC's `.obj`, beside its `.bas`). Nothing in it is a
template, a script or a test. **Each variant has its own folder in it** (`Programs/Current/`,
`Programs/Stock/`), holding exactly what you download for that variant, under the programs'
present names; every variant's are kept in git (proposal 0096, the maintainer 2026-12-01). A
program whose tool needs a folder of its own name (an Arduino sketch:
`Programs/<variant>/Baja-Drive/Baja-Drive.ino`) gets one: the one exception. The RoboNova's
variant folders would each hold:

| Stage | Program |
|---|---|
| 1 Bring-up | `Probe.bas` |
| 2 Its language, 4 Zero | `Zero-Check.bas` |
| 3 Power | `Power-Test.bas` |
| 5 Calibrate | `Calibration-Simple.bas`, `Calibration.bas` |
| later stages | `Mapping-Robot.bas`, `Routines.bas`, `Safe-Idle.bas`, `Owner-Safe-Start.bas` |

What makes them (`*.template.bas`, `*.template.moves.txt`, `regenerate_all.py`, `make_probe.py`,
their tests, `compiled.json`) stays under `Software/`, and now writes into `Programs/`. The 2009
programs (`Previous-Owner/`) are kept as a record, not to download, so they stay where they are.

**Then the rest of the robot's folder, as simple as it can be:** a look at what's at the top
of `Humanoid/RoboNova1/` and inside its `Software/` (`Mapping/` with 2 files, `Robot-Probe/`,
`Servo-Position-Decoding/`, `Simulation/` with 110, `roboBasic/`). For each folder: keep it,
merge it into another or bring it up a level. The aim is that someone new can guess where a
thing is from the top. This part is a list of proposed moves to agree before anything moves.

## Why it's worth it

Stages 1 to 5 (Get it working) are where a newcomer starts, and each one begins with "upload this
program". One folder, one deep, with only those files in it, makes that the easiest step to
follow on film and in the Getting Started guide. It also sets the layout `addrobot.py` gives every
new robot.

## What it would change

- **Shared or a robot's?** The rule (a `Programs/` folder at the top) is shared: `addrobot.py`
  makes it for a new robot, and the Program tab reads it through `robot.json`. The files moved are
  the RoboNova's.
- **`robot.json`:** `paths.programs` and `programming.folders` become `Programs`, and
  `paths.wiring` moves with whatever is decided for `Robot-Probe/`.
- **What makes the programs:** `regenerate_all.py` and `make_probe.py` write into `Programs/`. So
  do their tests, `compiled.json`'s record, and `check_all.py`'s checks on generated files and on
  the dart launcher (hazard G1: which programs may move ch 16).
- **Engines and docs that name the old folders:** `Software/Mapping/run_robot.py`,
  `Software/Mapping/rnmap/protocol.py`, `serve.py`'s tests, and about 26 Markdown files (the
  links check finds every one).
- **Decisions:** 0026 (kind folders, `Third-Party/` and `Private/`) and 0028 (the Control Room's
  folder) are read first. This one probably needs its own decision record, because "programs at
  the top, what makes them below" is a trade-off someone might reverse.
- **Safety:** none. No hardware changes, and the dart launcher's check follows the files.

## How we'd know it works

`check_all.py` passes, including links, generated files up to date, the dart launcher check, and
`test_programs.py`. The Program tab lists the same programs from the one folder. Bring-up's
"Open program" chooses `Probe.bas`. All PC-tested. Nothing about the robot changes.

## Other ways

- **Programs right at the top of the robot's folder**, no `Programs/`: one less click, but about
  ten `.bas` and `.obj` files beside `robot.json`, the READMEs and the other folders. Not chosen
  (the maintainer, 2026-11-26).
- **Leave the folders and rely on the Program tab**, which already lists both: it hides the
  depth in the Control Room, but not in roboBASIC's own Open dialog, on GitHub or in the guide.
- **Only move `Probe.bas` into `roboBasic/`:** one place, but still three deep, among the
  templates.

## Open questions

All answered by the maintainer, 2026-12-01:
- **Names:** kept as they are (`Probe.bas`, `Zero-Check.bas`), not numbered by stage: the stage
  numbers change with 0093 and 0095, and the Program tab lists them by stage anyway.
- **Other languages:** a sketch in a folder of its own name is the one exception. The arms'
  G-code files sit directly in the variant's folder.
- **The `.obj` files:** beside their `.bas`, where roboBASIC writes them.
- **Variants:** a folder each, `Programs/<variant>/`, every one in git (0096).
- **The rest of the robot's folder:** the proposed move for each of the RoboNova's `Software/`
  folders is drafted here as the first step of the work, for the maintainer to approve before
  anything moves.

## The work

Written 2026-12-02; marks as in the proposals' README. Each step *Needs judgement*; none touches
power or movement. Back up the folder before step 2 (no commits yet).

1. [x] **The layout, agreed with the maintainer** (below): which programs go in which variant's
   folder, what the folders are called, and each other move. *The maintainer's.*
   Agreed 2026-12-02: folders by the variant's id; `Probe.bas` and `Mapping-Robot.bas` only for a variant that
   talks back; `Simulation/` up to the top; every other move as listed below.
2. [x] **The moves, by `git mv`:** the RoboNova's programs into `Programs/<variant>/`, the rest as
   agreed; the Baja King's sketch into `Programs/stock/car_driver/` (the sketch exception).
   Done 2026-12-02 (a backup first: `_Not-In-Repo/_Backups/roost-2026-12-02-before-0060.zip`); the test RoboNova's
   programs too (`Software/Testbots/test_nova/Programs/current/`).
3. [x] **What reads or writes them:** `robot.json` (`paths`, `programming.folders`, `tests`),
   `regenerate_all.py` and `make_probe.py` writing each variant's folder, `compiled.json`, the Program
   tab (`Software/Programming/programs.py`: a variant's folder), `Development/generated.json`, the
   RoboNova's checks (the dart rules follow the files), `build_library.py`'s factory program,
   `addrobot.py` (a new robot gets `Programs/<its main variant>/`), the Baja King's `firmware.json`.
   Done 2026-12-02: `"programming"` takes `programs`, `sources` and `for_variants`; `programs.py` and `/api/programs`
   take a variant (the tab follows the variant picker) and the record is kept by variant; `robots.Robot.programs_dir`;
   the hand-written `Safe-Idle.bas` and factory program kept in `Software/roboBasic/` and copied into each folder;
   the RoboNova's scripts that moved up a level count their folders again; the `.gitignore` lines for its
   simulation's made data follow it. `build_library.py` reads the factory program from its source, not Stock's copy.
4. [x] **The links and words:** every Markdown file that names an old folder (the links check finds
   them), the RoboNova's `CLAUDE.md` and README, `Product/Features.md`, the glossary if a word changes;
   a decision record (programs at the top, what makes them below).
   Done 2026-12-02: every path that named a moved folder (links in the history kept working, their wording
   left), relative paths inside the moved files, the RoboNova's READMEs, `Programs/README.md`; Decision 0051.
5. [x] **Checks:** `check_all.py`, the RoboNova's and the Baja King's checks; the Program tab in the
   browser pane lists each variant's programs, and Native program control's *Open program* finds its
   program.
   Done 2026-12-02: `check_all.py` passes; the RoboNova's and the Baja King's checks (the RoboNova's move checks and
   arena tables queued again, as their fingerprints name the moved paths).

### The proposed layout (step 1, for the maintainer)

**`Programs/<variant>/`**, by the variant's id in `variants.json` (`stock`, `current`,
`gyros-head`), each holding what's downloaded for it, the same files made for each until 0096 makes
each from its own channels (`.obj` beside its `.bas`, kept out of git by `.gitignore` as now):

| Program | stock | current | gyros-head | Why |
|---|---|---|---|---|
| `Zero-Check.bas`, `Power-Test.bas`, `Calibration-Simple.bas`, `Calibration.bas`, `Routines.bas`, `Safe-Idle.bas`, `Owner-Safe-Start.bas` | yes | yes | yes | stages 3 to 9, any variant |
| `Probe.bas`, `Mapping-Robot.bas` | no | yes | yes | they answer over the Bluetooth module, which Stock hasn't |
| `Overall-Template-v272-fixed.bas` | yes | yes | yes | the factory program, fixed for v2.72 (Getting Started); `build_library.py` reads Stock's |

**What stays in `Software/`, and the other moves:**

| Now | Proposed | Why |
|---|---|---|
| `Software/roboBasic/` (templates, move lists, `regenerate_all.py`, `compiled.json`, `MoveLibrary.bas`, `Owner-Safe-Start.switch-report.txt`, `Previous-Owner/`) | stays | what makes the programs, and the 2009 record (`MoveLibrary.bas` is a listing, not a program) |
| `Software/Robot-Probe/` (`make_probe.py`, `test_probe.py`, `wiring.json`) | the two scripts into `Software/roboBasic/`; `wiring.json` up to the top | one place makes every program; the wiring sits beside `body.json`, as the RoboZak's and the demo robots' do |
| `Software/Mapping/` (`robonova1.json`, `test_robot_program.py`) | the profile up to the top; the test into `Software/` | the RoboZak and the Baja King keep their profiles at the top |
| `Software/Simulation/` | up to the top: `Simulation/` | as the RoboZak and every demo robot have it |
| `Software/Servo-Position-Decoding/` | into `Addons/Controller-Upgrade-ESP32/` | it's for that add-on (reading the servos without the MR-C3024) |
| `Chair/` | into `3D-Models/Chair/` | a printed part, with the others |
| `Install/RoboBASIC-Windows-fix/` | into `Software/roboBasic/Windows-fix/` | setting up roboBASIC, beside what uses it |
| `Docs/` (the reference list) | stays | the robot's papers, linked from Getting Started |

The RoboNova's folder would then be: `Programs/`, `Software/` (its code: `roboBasic/`,
`robot_checks.py`, the test), `Simulation/`, `3D-Models/`, `Addons/`, `Mission/`, `Media/`, `Docs/`,
`Proposals/`, `Third-Party/`, `Private/`, and the files at the top.

## Discussion

- 2026-11-26, the maintainer: native programs needed for the initial steps should be in the
  RoboNova's own folder, or one folder deep at most; the folder structure as simple as possible.
- 2026-11-26, the maintainer: a `Programs/` folder, not the robot's folder itself.
- 2026-12-01, the maintainer: accepted, to be done before the first commit (0003) so the files move
  before history starts; the open questions answered (above), with every variant's programs in
  git, one folder per variant.
