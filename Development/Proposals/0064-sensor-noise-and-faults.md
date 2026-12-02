# 0064: Sensor noise and faults: simulated sensors that go wrong the way real ones do

| | |
|---|---|
| **Status** | Parked (2026-12-02) |
| **Opened** | 2026-11-26 |
| **Robots** | Any with sensors (the RoboNova and the demo robots first) |
| **Area** | Mapping (the simulator, `Software/Mapping/`); the add-ons (`Software/Addons/`) |
| **Issue** | (none yet) |

**Parked** (the maintainer, 2026-12-02: the real robot first). What would bring it back: a step on a
real robot meeting the problem this simulates.

One of a set of simulations to help with building robots (0062 to 0074), written 2026-11-26.

## The problem

The mapping simulator ([`Mapping/`](../../Software/Mapping/README.md)) already gives each run its own
floor and noise. But real sensors fail in ways that random noise doesn't show:

- **sonar** misses a wall met at a slant (the echo bounces away), sees a phantom from an echo off two
  walls, and goes blind to soft things (curtains);
- **IR and ToF** read differently on black, shiny or see-through surfaces, and in sunlight;
- **a compass** is thrown off by the robot's own motors, battery current and steel nearby, more when
  the servos are working;
- any sensor can **stick, drop out or return nonsense** for a moment (a loose lead).

A map that's good in the simulator can then fail in the room, and nothing tells the person which
sensor or which surface was the cause.

## The idea

- **A fault model per sensor type**, in its add-on: what it gets wrong, and how often. Arenas get
  **surface types** on their walls and objects (hard, soft, black, shiny, glass), which the models read.
- **A compass disturbed by the robot itself:** its error grows with the current the servos draw (from
  0063's power estimate) and near steel marked in the arena.
- **Fault drills:** a run with a chosen fault switched on (the front sonar dead for ten seconds, the
  compass stuck), to see whether the mapper notices and copes.
- The results tables (from `batch.py`) gain a row per fault drill, so a change to the mapper shows
  whether it copes better or worse.

## Why it's worth it

It makes the Map and Find stages' simulated results honest about the room, and it tells the person
which add-on to fit for their floor (sonar or ToF). Fault drills test the mapper's safety (does it
stop when it's blind?).

## What it would change

- **Shared or a robot's?** The fault models are shared (`Software/Mapping/`, the generic add-ons in
  `Software/Addons/`); a real part's numbers go in that robot's add-on.
- Arenas gain surface types (their format, and the arena editor if there is one).
- Decisions to read first: [0019](../Decisions/0019-experiments-scheduler.md) (experiments are
  scheduled), [0018](../Decisions/0018-low-sensors.md) (low sensors), 0025 (stages and simulator keys).
- **Safety:** none new; it may show the mapper driving on when a sensor has failed.
- The results tables go out of date when it lands: scheduled, never run directly.

## How we'd know it works

A test per model (a slanted wall gives the miss rate it should). The fault drills as scheduled
experiments, in the tables with ranges. Simulated; checked against the real sensors on the robot
later (a log of the sonar against a slanted board: the maintainer's).

## Other ways

- **More random noise:** easy, but teaches the mapper nothing about real failures.
- **Ray tracing the sound:** much slower, and more than a home robot needs.

## Open questions

- Which faults first (suggested: the sonar's slant miss and the disturbed compass, the RoboNova's).
- Where the numbers come from for each part: datasheets, or a quick test on the robot.

## Discussion

- 2026-11-26, Claude: written at the maintainer's request.
- 2026-12-02: parked by the maintainer with the rest of the set (0062 to 0074): the real robot first.
