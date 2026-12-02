# 0012. The dart launcher's own moves, and one name for it

**Date:** 2026-11-14 · **Status:** Accepted

## Context
The RoboNova's right-hand add-on fires rigid printed darts
(`Humanoid/RoboNova1/Addons/Dart-Launcher/`). The project is meant to be safe for education, so
it is called a *dart launcher* (code: `dart`) everywhere, and the library needs *load dart* and
*fire dart* moves. Its trigger servo (ch 16) must never be moved by a body move, so no body
move can fire a loaded dart (`Development/Hazard-Log.md` G1).

## Decision
- **One name**, everywhere: *dart launcher* in prose, `dart` in code (`dart_aim`, `dart_load`,
  `DartLoaded`, `R_dart`, `Addons/Dart-Launcher/`), the 2009 program and its kept original
  (`library/source/`) included, so Owner-Safe-Start is still checked against it label by label.
- **Two dart moves** in the library, `dart_load` (ch 16 to 160) and `dart_fire` (ch 16 to 100).
  They move only ch 16, never the body. Every body move leaves ch 16 alone.
- **Where they may be used:** only behind a deliberate key, as `Owner-Safe-Start.bas` does with
  its guarded `dart_load` routine. `check_all.py` fails if a routine, course or mapping
  program (`Routines.bas`, `Mapping-Robot.bas`, `Calibration.bas`, ...) includes either.

## Consequences
- Hazard G1's control: the trigger moves only in the two dart moves, never in a body move,
  never in an automatic program, checked automatically.
- The programs' LCD text says "Dart" (`Unload dart 1st` keeps to 16 characters).
