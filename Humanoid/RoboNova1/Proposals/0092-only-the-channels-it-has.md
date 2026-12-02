# 0092: The RoboNova drives only the channels it has

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-11-28 |
| **Robots** | Humanoid/RoboNova1 (every variant) |
| **Area** | Its move library (`Simulation/moves/`: `library/moves.json`, `build_library.py`, `gen_bas.py`), its program templates (`Software/roboBasic/*.template.bas`, `make_routines.py`, `Software/roboBasic/make_probe.py`), its `variants.json`; the shared side is proposal [0078](../../../Development/Proposals/0078-a-robot-is-its-moves.md) (Decision [0045](../../../Development/Decisions/0045-a-body-change-makes-a-new-robot.md)) |
| **Issue** | (none yet) |

The RoboNova's part of 0078, written 2026-11-28 at the maintainer's request.

## The problem

The RoboNova's body is its 16 stock servos (ch 0-4, 6-8, 12-14, 18-22: its own drawing,
`body.json`, Decision 0045). Its moves and programs reach beyond them:

- **The library's moves drive eight more channels.** Of its 82 moves, 13 set ch 5 and 13 set ch 23
  (hip yaw: SwivelHips, which stock hasn't got); 15 set ch 9 and 15 set ch 15 (the grips); 12 set ch
  10 (always 100: a head held centred), 12 ch 11 and 12 ch 17 (spares); and `dart_load` and
  `dart_fire` set ch 16 (the trigger). The moves came from Hitec's set, written for every add-on at
  once. `variants.json` still lists ch 10 in `move_channels`, so a head add-on on ch 10 counts as a
  change to the body.
- **Its programs switch servos on by group.** Every template does `MOTOR G6A`, `MOTOR G6B`,
  `MOTOR G6D` (ch 0-5, 6-11 and 18-23) and `MOTOR 15`, so stock powers ch 5, 9, 10, 11, 15 and 23
  with nothing on them, or with the add-on of another variant; `GETMOTORSET G24` reads a mask that
  includes ch 9 and 15.
- **Nothing checks it:** `check_all.py` checks the dart trigger is only in the dart moves (hazard G1),
  but not that a move stays inside the body.

## The idea

**Every program, and every move it carries, made for one variant: only its channels** (the body's,
and its add-ons' own: `robots.Robot.channels`, Software/commands.py for anything sent live).

1. **The library keeps its moves whole; what's sent is cut.** `gen_bas.py` writes a move for a
   variant with a blank for every channel the variant hasn't got (it already writes blanks for a
   channel a move doesn't set), so a grip's channel is driven only on a variant with that grip, the
   head's only with the head, the trigger only with the launcher. The moves that only make sense
   with an add-on (`grab`, `dart_aim`, the yaw turns) are offered only to a variant that has it.
2. **ch 10 out of `move_channels`** (its value, 100, kept for a variant with a head), and **ch 11 and
   17's values dropped from the library** (the maintainer, 2026-11-28: no add-on uses them; a future
   one's moves set them again). `move_channels` then matches the body, so it can go:
   `robots.Robot.moved_channels()` is then the body's alone. The grips' channels are counted already:
   the Hitec grip gives a channel per hand (`channels_each`: left 9, right 15), built 2026-11-28 under
   0078.
3. **Switched on one channel at a time:** `MOTOR 0` ... `MOTOR 22` for the variant's channels, in the
   order the templates use now (legs, then arms), never a group with a gap in it; `GETMOTORSET`'s mask
   made from the same list, so it reads only those (hazard M1: still before any `MOTOR`).
4. **Builds by variant:** each program (Owner-Safe-Start, Calibration, Mapping-Robot, Routines, ...)
   is made for the variant it will run on (with 0080's builds by variant, phase 6); `regenerate_all.py`
   makes each, and `compiled.json` says which variant each was made for. **Owner-Safe-Start too: one
   build per variant** (the maintainer, 2026-11-28), each switching on exactly its variant's channels,
   which `check_all.py` can check; not one build that powers a channel only if a servo answers.
   **Built together with 0080's programs, in phase 6** (the maintainer, 2026-11-28): one pass over the
   templates, one regeneration, the results out of date once.
5. **The check:** `check_all.py` refuses a generated program that switches on or moves a channel its
   variant hasn't got, and a move that needs a channel outside the body unless an add-on of the
   variant gives it (the check moved here from 0078's step that split `body` add-ons).
6. **The SwivelHips RoboNova** becomes a robot made from this one (`addrobot.py`'s `made_from`, from
   Current), its drawing gaining the hip-yaw joints on ch 5 and 23, its own moves (the yaw turns).

## Why it's worth it

- **A channel with nothing on it is never powered,** and an add-on's servo moves only on the
  variant that has it: less current at power-up, and nothing moving that the person didn't plan.
- **The trigger (ch 16) is switched on only with the launcher,** as well as moved only by the dart
  moves: G1 gets a second barrier.
- What the robot does matches what its drawing and the simulator say it has.

## What it would change

- **Shared or the RoboNova's?** The RoboNova's: its library, generators, templates and variants.
  The rule, the channels and `commands.py` are shared (0078, done).
- **Generated files:** every RoboNova program is made again (`regenerate_all.py`), per variant; the
  move library's generated files if `build_library.py` changes; the physics and simulation results go
  out of date and are scheduled, not run (Decision 0019).
- **Safety:** `../../../Development/Hazard-Log.md` reviewed first. G1: "the trigger's channel is
  switched on only on a variant with the launcher". M1: switching each channel on alone may take
  longer at power-up; check the servos don't jump (`GETMOTORSET` first, as now). Never robot-tested
  until the maintainer runs it.
- **Decisions:** 0012 (the dart moves and their names) unchanged; 0045 carried out for this robot.

## How we'd know it works

- **PC-tested:** the new check passes on every generated program (no `MOTOR` or move value for a
  channel the variant hasn't got); stock's programs switch on exactly its 16 channels; Current's
  add 9, 15 and 16 (the trigger only in the dart moves' keys, as now); `test_routines.py`,
  `test_robot_program.py` and `test_builds.py` pass.
- **Simulated:** the moves cut to stock give the same frames on the 16 body servos as before (the
  move library's own check), so the physics results on stock don't change.
- **Robot-tested (the maintainer's):** the stock RoboNova switched on with the regenerated
  Owner-Safe-Start, nothing on ch 5, 9, 10, 11, 15, 17 or 23 powered (each felt limp), no servo
  jumping, filmed.

## Other ways

- **Leave the groups, blank the values:** still powers empty channels (and an add-on's servo on a
  variant without it), so it misses the point of 0078.
- **Strip the add-on channels from the library itself:** loses the grip and head moves for the
  variants that have them; the library should stay whole and be cut per variant.

## Open questions

Answered by the maintainer on 2026-11-28 (under **Discussion**); the text above says what was chosen.

## The work

Added when it's Accepted.

## Discussion

- 2026-11-28, the maintainer: write the RoboNova's part of 0078 (its moves cut to its channels, its
  programs switching on channel by channel).
- 2026-11-28, the maintainer, on the open questions: ch 11 and 17's values dropped from the library;
  the grips' channels per hand now (built the same day under 0078: `channels_each` in the add-on
  format); Owner-Safe-Start one build per variant; built together with 0080's programs, in phase 6.
