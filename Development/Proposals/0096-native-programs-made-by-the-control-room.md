# 0096: A variant's native programs made by the Control Room, from its add-ons and its moves

| | |
|---|---|
| **Status** | Done 2026-12-02, PC-tested (accepted by the maintainer 2026-12-01; changed 2026-12-02 to one Python maker, Decision 0052) |
| **Opened** | 2026-11-29 |
| **Robots** | Any with native programs (the RoboNova first: roboBASIC) |
| **Where** | On the PC |
| **Area** | `Software/Programming/programs.py`, the Control Room's Program tab and each stage's *Upload* step, `serve.py`; each robot's templates (`Humanoid/RoboNova1/Software/roboBasic/`, `make_probe.py`); `check_all.py` |
| **Issue** | (none yet) |

## The problem

A robot's native programs (the RoboNova's `.bas` files) are made here, in the repository: by
`regenerate_all.py`, run by hand or by an AI assistant after a change, and kept in git. So:
- a change to a variant (an add-on on or off, a channel, a move) means someone remakes every
  program and checks the diff, as on 2026-11-29 when the RoboNova's Current lost its launcher and
  Bluetooth module;
- the programs on disk are made for one variant (the main one), not the one being worked on;
- remaking them can pull in changes nobody asked for (the move library rebuilt by mistake the same
  day, undone).

Proposal 0080 (group E) and the RoboNova's 0081 and 0092 already say each program is made *for a
variant*: its channels, how it answers, its sensors. They don't say who makes it, or when.

## The idea

**The Control Room makes a variant's native program when it's needed, from what it knows:** the
variant's add-ons (what it senses, how it answers, which channels it has), its move library, and the
robot's templates. Nobody remakes them in the repository.

- **At the stage's *Upload* step** (and on the Program tab), the program for the stage and the chosen
  variant is made then and there. It's shown, checked (`programs.py`'s check: the reserved words,
  the size limit, only library moves, only its channels), and written where the native tool opens
  it. Then the person compiles and downloads it in the native tool, as now (roboBASIC's protocol
  isn't published).
- **The first stages' programs come first,** the ones every robot needs and that can be made from
  what's known alone:

  | Stage | Program | Made from |
  |---|---|---|
  | 2 Native program control | the show-me probe (0076), or the live probe for a link | the drawing's channels, the add-ons' sensors, how it answers |
  | 3 Power | the power ramp (0077) | its channels, its moves |
  | 4 Zero | Zero-Check | its channels, its standing pose |
  | 5 Calibrate | Calibration-Simple, then Calibration | its channels, its moves, its sensors |
  | 6 Its moves | the move library's program | the moves valid on that variant |
  | 7 Matches its simulation | the script, as a program | the script and its moves |

  Later programs (Mapping-Robot, the owner's programs) follow once these work.
- **What's kept in git:** the source (the templates, the move library, the add-ons, the robot's
  settings) **and every variant's made programs**, in `<robot>/Programs/<variant>/` (proposal 0060),
  so someone with only the robot and its native tool can take a ready program from GitHub (the
  maintainer, 2026-12-01). The Control Room writes them there when a variant changes, so the change
  and its programs land together; the record of what was compiled and downloaded (`programs.py`'s
  fingerprints) is kept as now.
- **`check_all.py` checks the made programs against the maker:** each program is made for every
  variant into a temporary folder, must pass its check, and must match the copy in git.
- **One maker, in Python, everywhere** (the maintainer, 2026-12-02; Decision 0052): `serve.py` runs it on
  the PC, `check_all.py` and the robot's regenerate script call it, and the hosted copy (no `serve.py`) runs
  the same `.py` files in the page by Pyodide, as it already runs the mapper (`js/python.js`), with the
  robot's files fetched into its file system first. No JavaScript port: nothing to keep in step. So the
  maker and all it imports stay standard-library Python, and its steps are function calls, not processes.

## Why it's worth it

A variant gets programs made for it, at the moment it needs them, without anyone (or any AI
assistant) remaking files by hand. A change to the add-ons or the moves reaches the robot's
programs by itself. The repository holds only what people write. And a new robot of a known
controller gets its first programs from its drawing and add-ons alone.

## What it would change

- `Software/Programming/programs.py`: `make(robot, variant, program)` returning the text and its
  check, built on each robot's `regenerate` hook taking a variant. `serve.py`:
  `POST /api/program/make` (in `openapi.json`).
- The Control Room: the *Upload* step and the Program tab make the program for the variant chosen,
  show it, and say what it was made from.
- The RoboNova's templates and `make_probe.py` take a variant (0081's and 0092's work feeds this);
  `regenerate_all.py` stays as the command-line way to make them, writing to `Programs/<variant>/`.
- `.gitignore`: the `Programs/` folders allowed (0060 moves the `.bas` files there; the owner's own
  programs, which aren't generated, stay where they are).
- `check_all.py`: the made-for-every-variant check, each matching its copy in git, in place of the
  main variant's freshness check.
- The hosted copy: the same Python maker run in the page by Pyodide (`js/python.js` loads its files and the
  robot's); a test that the maker imports only the standard library and the project's own modules.
- `Product/Features.md`; the RoboNova's `CLAUDE.md` and `Software/roboBasic/README.md` (how its
  programs are made).
- **Decisions:** generated programs stay in git, as now, so nothing is reversed and no decision
  record is needed for that; one only if building it turns up a trade-off.
- **Safety:** each made program is still compiled and tried lying down, hand near the switch, before
  it stands. A program made for one variant is never offered for another: the record names the
  variant, and the Upload step warns if the robot's recorded variant differs. Hazard G1's dart rule
  is checked in every program made, as now.

## How we'd know it works

PC-tested: `check_all.py` passes. For the RoboNova's Stock, Current and gyros-head, the Control Room
makes stages 2 to 7's programs, each passing its check, each using only that variant's channels,
and Current's and Stock's probes answer by beeps (no link). Then compiled in roboBASIC and
robot-tested by the maintainer, a program at a time, with a date.

## Open questions

None left: all three answered by the maintainer on 2026-12-01 (Discussion).

## The work

Written 2026-12-02, after 0060 and 0080 group E (both done) and Decision 0052 (one Python maker); marks as
in the proposals' README. None moves a robot: each made program is still compiled and tried by the
maintainer, lying down, hand near the switch.

1. [x] **The maker as function calls:** the RoboNova's pipeline (`gen_bas.py`'s writer, `make_routines.py`,
   `make_probe.py`, `regenerate_all.py`) callable in one process, no subprocesses, so a program for one variant
   is made by `programs.py` `make(robot, variant, program)` -> its text, what it was made from and its check;
   `regenerate_all.py` a thin loop over it. A test that the maker imports only the standard library and the
   project's own modules. *Needs judgement.*
   Done 2026-12-02: `gen_bas.make()`, `make_routines.make()`, `make_probe.text()`; `regenerate_all.make_program(name, variant)`
   (only the filming sessions still run as a process); `programs.py` `make()`, `write()`, `remake()`, `wanted()`.
2. [x] **The check a made program must pass:** `programs.py`'s check (roboBASIC's keywords, its size against the
   controller's memory), only library moves, the dart rule (hazard G1), and only its variant's channels (what
   0092 makes true of the templates: until then, said, not failed). *Needs judgement.*
   Done 2026-12-02: `programs.py` `check_made()`: roboBASIC's check, the robot's own `check_program` (the RoboNova's dart rule,
   its list shared with its checks), and a note for each channel the variant hasn't (today Stock's programs move the grips'
   channels 9 and 15: 0092's to fix). No size limit yet: the MR-C3024's isn't recorded.
3. [x] **The Control Room makes them:** `POST /api/program/make` (in `openapi.json`); the Program tab and each
   stage's *Upload* step make the program for the chosen variant, show it and its check, say what it was made
   from, and write it to `Programs/<variant>/`; a warning where the robot's recorded program is another
   variant's. *Needs judgement.*
   Done 2026-12-02: `POST /api/programs/make` (in `openapi.json`); the Program tab's *Make it for this variant* (its check, what
   it was made from, the same as its copy or not, *Write it* where it differs), made at once from a stage's *Upload* step; a
   warning when what's on the robot was made for another variant. Tried in the browser pane on Current and Stock.
4. [x] **A variant changed, its programs made again:** saving a variant (its add-ons, its sign) remakes its
   programs into its folder, so the change and its programs land together; a new variant gets its folder.
   *Needs judgement.*
   Done 2026-12-02: `serve.py` `remake_programs()` after a variant is saved (its add-ons, its sign); the variant dialog says what
   changed. `test_programs.py` (a stand-in maker, a temporary folder).
5. [x] **The hosted copy:** `js/python.js` loads the maker's files and the robot's (its `robot.json`, variants,
   add-ons, move library, templates) into Pyodide, and the Program tab makes a program there as it does with
   `serve.py`, saying it's only shown (the hosted copy can't write files). *Needs judgement.*
   Done 2026-12-02, PC-tested: `Software/Programming/maker_files.py` makes `Software/Control-Room/maker-files.json` (the files the
   maker reads, found by an audit hook; a web host can't list folders); `js/python.js` `makeInPage()`; the Program tab on the
   hosted copy lists and makes the variant's programs in the page, to download. `check_all.py` makes every program from only the
   listed files and compares; the page itself isn't tried (Pyodide doesn't load in the browser pane).
6. [x] **`check_all.py`:** every variant's programs made into a temporary folder, each passing step 2's check
   and matching its copy in git (in place of today's freshness check). *Settled once step 2 is done.*
   Done 2026-12-02: *Generated programs up to date* also fails a made program that fails its check; *The maker's files for the
   hosted copy* added.
7. [x] **The words:** `Product/Features.md`, the RoboNova's `CLAUDE.md` and `Software/roboBasic/README.md`, the
   Programming README.
   Done 2026-12-02.

## Discussion

- 2026-11-29: written at the maintainer's request: the native programs shouldn't need remaking in
  the repository; at least the first few should be made by the Control Room once it knows the add-ons
  and the moves. Goes with 0095 (stages 1 to 7 done with native programs).
- 2026-12-01, the maintainer: accepted, all of it before the first commit, with the open questions
  answered: **every variant's** made programs kept in git, in `Programs/<variant>/` (0060), not only
  the source (asked why not in git: so they can be read and downloaded from GitHub without the
  Control Room); the hosted copy makes them too, the maker ported to JavaScript; 0080 group E (the
  `say_`, `hear_` and `read_` routines) comes first, its templates written straight into this.
- 2026-12-02, the maintainer: not a JavaScript port. One Python maker, run by Pyodide on the hosted copy as the
  mapper already is, rather than two doing the same job (Decision 0052). The cost: a few seconds the first time
  a program is made in a session on the hosted copy.
