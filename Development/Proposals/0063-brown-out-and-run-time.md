# 0063: Brown-out and run time: when the controller would reset, and how long a charge lasts

| | |
|---|---|
| **Status** | Parked (2026-12-02) |
| **Opened** | 2026-11-26 |
| **Robots** | Any with a battery (the RoboNova first) |
| **Area** | Simulation (the physics' power estimate); the Model tab; the Power stage |
| **Issue** | (none yet) |

**Parked** (the maintainer, 2026-12-02: the real robot first). What would bring it back: a step on a
real robot meeting the problem this simulates.

One of a set of simulations to help with building robots (0062 to 0074), written 2026-11-26.

## The problem

The physics already estimates the power **now**: each servo's current, the total, the battery's
voltage under that load and the watts (`electrics()` in `physics.py`, with the numbers in the robot's
`robot.json` `electrics`, and `warn_v` and `stop_v` for the battery). What it doesn't say:

- **whether the controller would reset.** When many servos start at once, the voltage dips for a
  moment. If it falls below what the controller needs, the board resets mid-move and the robot drops.
  The estimate gives the voltage, but nothing compares it with the controller's limit, or looks for
  the worst moment in a move.
- **how long a charge lasts.** The batteries have `mah`, but nothing adds up the draw over a program
  to say how many minutes of mapping or dancing a pack gives.

## The idea

- **Brown-out check, per move:** the lowest voltage in the move (and when), against the controller's
  reset voltage (a new number per controller) and the battery's `stop_v`. A move that dips below is
  flagged, with the servos that were starting together at that moment.
- **What would fix it:** the same move with the servos started a little apart, or with the LiFePO4
  pack, shown side by side (the capacitor in the lead, [Decision 0009](../Decisions/0009-capacitor-in-lead.md),
  as a setting once its size is known).
- **Run time:** the charge used by a program or a mapping run, from the draw over time, and so the
  minutes a full pack would give, and when `warn_v` would be reached.
- Both in the Model tab's Sim readiness and on the Power stage.

## Why it's worth it

A brown-out is one of the most confusing faults a hobby robot has (it looks like a bad program), and
it can drop the robot. The Power stage's test asks "whether the voltage sags": this answers it before
the robot is switched on, and the watt meter then checks it.

## What it would change

- **Shared or a robot's?** Shared (`Software/Simulation/physics/`, next to `electrics()`); the
  controller's reset voltage in its robot's `robot.json` `electrics`.
- No new page. The Power stage's notes can link to the result.
- Decisions to read first: 0009 (capacitor in the lead), 0015 (physics simulation).
- **Safety:** none new on the PC. It finds a hazard (the robot dropping) that the hazard log already has
  under power.

## How we'd know it works

A test with a made-up battery and every servo stalling at once: the dip matches the sum by hand. The
library through it as a scheduled experiment. Simulated, then compared with the watt meter on the
Power stage (the maintainer's, robot-tested with a date).

## Other ways

- **Only measure it on the robot** (the Power stage's ramp, 0061): needed anyway, but finds a brown-out
  by having one.

## Open questions

- The MR-C3024's reset voltage: from its manual, or measured.
- Whether the battery's voltage falls as it empties in the run-time sum (a curve per battery type), or
  stays at `volts` (simpler, too hopeful).

## Discussion

- 2026-11-26, Claude: written at the maintainer's request; builds on the power estimate that's there.
- 2026-12-02: parked by the maintainer with the rest of the set (0062 to 0074): the real robot first.
