# 0023. "Done" means a run did its mode's task, judged on where it really went

**Date:** 2026-11-17 · **Status:** Accepted

## Context
An experiment table needs one column that says whether a run did what its mode is for:
- **What the robot believes** (it explored, turned for home and stopped) isn't checked against
  where it really was, and is also true when it gave up because it couldn't plan a way home.
- **Reaching the end** (within 30 cm of the finish) means nothing in map mode, where the
  explorer's job is to see the space; in route and find mode a point can be skipped after 60
  moves without getting closer (Decision 0013), so a run can miss the finish and still stop.

## Options
1. **Show both and explain them.** Cheap, but no column answers "did it work?"
2. **One Done column per mode, from the true path.** Each mode states its task; a run is done
   only if it did that, where it really went.
3. **The same, with each experiment able to set its own goal** (e.g. 90 % mapped). More
   flexible, but the viewer and the table would have to agree on goals carried with each
   experiment; left until a comparison needs it.

## Decision
Option 2. `Software/Mapping/simrun.py` (`TASKS`, `judge`), on the robot's true path:
- **map mode:** mapped at least 95 % of the floor, and stopped within 30 cm of the start;
- **route mode:** came within 30 cm of every route point, in order, and stopped within 30 cm of
  the start;
- **find mode:** came within 30 cm of the finish, and stopped within 30 cm of the start.

Each run also records why it wasn't done (e.g. "route point 9 of 12 missed; stopped 214 cm from
the start"). The tables show **Done** first, then **End** (reached the finish) and **Thought
done** (what the robot believed), since the gap between belief and truth matters on the real
robot too.

## Consequences
- 30 cm home is looser than the explorer's own 12 cm (which is on its belief); 95 % mapped is a
  judgement. Both are constants in `simrun.py`: changing them changes the simulator's code
  fingerprint, so every cached run is computed again.
