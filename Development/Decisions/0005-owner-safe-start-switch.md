# 0005. Owner-Safe-Start calls the library only where nothing is lost

**Date:** 2026-11-12 · **Status:** Accepted

## Context
`Owner-Safe-Start.bas` is the maintainer's own 2009 start-up program, with its moves written
out. Switching every routine to `GOSUB mv_...` would lose fall guards inside routines and grow
the program (the library writes loops and MOVE24 lines out in full).

## Options
- Switch every routine.
- **Switch only routines that lose nothing**, and keep the rest as written, proven to move the same.

## Decision
The second (`switch_program.py`): a routine calls the library only where the library move is
identical (the owner's own moves, Decision 0027); every other routine is kept as written, with
its reason in `Owner-Safe-Start.switch-report.txt`. The original is kept in
`Humanoid/RoboNova1/Software/Simulation/moves/library/source/`.

## Consequences
- The program stays the size it was; the controller's memory isn't strained.
- `check_all.py` verifies on every run that every routine still moves the same.
