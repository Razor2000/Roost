# 0007: Compile the rest of the programs

| | |
|---|---|
| **Status** | Accepted |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "Next: on the robot") |
| **Robots** | Humanoid/RoboNova1 |
| **Where** | On the robot |
| **Area** | Moves and programs (`../../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (the rules are the shared ones:
`../../../Development/Proposals/README.md`, "How a proposal goes").

## The work

- [ ] **Compile the rest:** `Mapping-Robot.bas` (with the SwivelHips commands), `Routines.bas`
  and `Owner-Safe-Start.bas` (then check keys 1 and 3 with the dart out). Watch for reserved
  words as variable names (avoid short names that could be commands), `mv_` labels up to 21
  characters, `CONST` used as a port or channel number, `MOD` and the `MUSIC` notes. Fix the
  template, regenerate (`regenerate_all.py`) and re-run `test_robot_program.py` and
  `test_probe.py`. Press *It compiled* or *It's on the robot* in the Program tab after each one;
  try *Open in roboBASIC* (whether `rbv2.exe` opens the file it's given).

## Discussion

- 2026-11-19: moved from `NEXT-STEPS.md` as it was written there.
- 2026-11-19: moved from `Development/Proposals/` into this robot's folder, which now holds its
  proposals (the shared list keeps only the software's). Its number stays.
