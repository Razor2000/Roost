# 0047. Physics before the arena: an arena simulation runs only on moves the physics check passed, moved by what it measured

**Date:** 2026-12-01 · **Status:** Accepted (the maintainer's, with proposal [0089](../Proposals/0089-physics-before-the-arena.md)); builds on [0015](0015-physics-simulation.md), [0019](0019-experiments-scheduler.md), [0031](0031-freshness-by-section.md) and [0046](0046-the-simulation-runs-a-variants-fit.md); changes what [0035](0035-demo-robots-marked-robot-tested.md)'s demo robots have ready

## Context
The mapping simulator and the physics simulation never met. An arena run moved the robot by its profile's
hand-worked numbers and never asked whether a move stays up, so a variant's 30-run table could rest on a
move that falls in the physics (the example humanoid's `jump_forward`), and stage 7 (Matches its simulation)
compared the real robot against those runs. By 2026-12-01 every example that maps has a physics model
(0086, 0082 to 0084), but the profiles' moves and the physics' checks weren't linked: only the RoboNova's
names matched, and a car's or a quadcopter's profile move is one command while the physics checks whole
drives and flights.

## Options
- **A label, not a gate:** arena results marked "moves not physics-checked", every robot keeping its runs;
  but a table resting on a falling move would still exist and still be compared against at stage 7.
- **Refuse any run with a failing move:** nothing changes without someone choosing it, but every variant
  with one failing move would be refused until its list changed.
- **A hard rule, a failing move left out:** a run uses only the moves that passed, moved by the physics'
  numbers; robots with no physics model have no arena runs.

## Decision
The hard rule (proposal 0089, the maintainer 2026-11-28 and 2026-12-01):

- **No physics model, no arena simulation.** A robot that maps needs its model and a move check; a
  variant's physics is its own weights from its add-ons (0046).
- **Each profile move says what the physics runs for it** (its `"physics"` field): a walker's names its
  library move, a car's is the drive step its command does, a quadcopter's the flight targets it does.
- **Only the moves that passed** (its kind's word: up or stands, drives, flies) are used; a failing move,
  or one with no `"physics"`, is left out and the table names it. A failing or missing get-up refuses the
  run, and so does a variant left without what its kind must keep (a walker: forward and a turn each way;
  a car: forward, backward and a turn each way; a quadcopter: takeoff, land, forward and a turn each way).
- **The physics supplies the moves' numbers** (`dx`, `dy`, `dth`, `time_s` and their spread), from 10
  seeded runs with masses ±10 %, friction ±20 %, speed, torque or thrust ±10 %, marked simulated; a number
  measured on the robot (Calibrate) beats them, and the profile's guesses stay only as a starting point.
- **A missing or out-of-date move check is queued ahead of the experiment** that needs it (never started:
  Decision 0019); an arena table goes out of date with the physics results it used.

## Consequences
- Every arena result rests on moves that are at least physically plausible (not proven: Decision 0015).
- A robot with no physics model has no arena tables: today only `Hexapod/Spider`, until it has a model.
- Every saved arena table and move check is made again once, when 0089 lands (one press of Start).
- Reversing it means arena runs for robots without physics again, on hand-worked numbers, and tables that
  may rest on moves that fall.
