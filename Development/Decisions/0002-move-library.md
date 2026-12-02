# 0002. Every robot move comes from one balance-checked library; programs are generated

**Date:** 2026-11-11 · **Status:** Accepted

## Context
A robot's programs can hold hundreds of hand-written move lines, with no check that a pose
stays standing, and copies of the same move drifting apart.

## Options
- Hand-write the moves in each program.
- **One library of named moves**, each checked by a static balance check against a model of
  the robot, with programs generated from templates that call only library moves.

## Decision
The library: `Humanoid/RoboNova1/Software/Simulation/moves/library/moves.json`, generated into
roboBASIC subroutines (`gen_bas.py`, with a round-trip proof); programs are template + move list
(`Humanoid/RoboNova1/Software/roboBasic/regenerate_all.py`). `check_program.py` enforces
"library moves only". Moves are designed by code on the robot model (`design_moves.py`,
Decision 0027) or made from data files (calibration, SwivelHips, walk styles, dances), never
typed as frames.

## Consequences
- A move can't reach the robot without its balance result being recorded; flagged moves stay
  "needs review" until tested held.
- Generated files are never edited by hand (`Development/check_all.py` catches it).
- The balance check is static (momentum ignored); the physics simulation (Decision 0015) covers
  the rest, and fast moves still need care on the robot.
