# 0025. Stages 1-14 in four groups; the simulator keeps its own keys

**Date:** 2026-11-19 · **Status:** Accepted; amended by [0030](0030-phases-and-stages.md); its simulator keys replaced by [0046](0046-the-simulation-runs-a-variants-fit.md)

## Context
A robot's mission needs stages that read in order, with groups that show what each part is
for: getting the robot working, what the stock robot can do, building it back up, and handing
over to ROS 2. Some sensor additions are nearly the same (IR, sonar or laser on the same pan
servo) and others quite different (position fixes from outside the robot), and the numbering
should show which. A robot's builds should be named for the stages that add them.

The simulator's stage keys (`"6"`, `"6low"`, `"7L"`) are part of every saved run's fingerprint
(`Software/Mapping/batch.py`), and `rnmap/sim.py` is part of its code fingerprint: renaming a key
or editing a label there throws away every saved result.

## Options
1. **One numbering everywhere, the simulator's keys included:** simplest to read, but every
   experiment runs again after any renumbering.
2. **The stages for people; the simulator keeps its keys inside, with a map from each key to
   its stage** for everything shown.

## Decision
Option 2. Stages 1-14 in four groups (`Software/Mapping/stages.json`):

| Group | Stages |
|---|---|
| Pre-map: getting the robot working | 1 bring-up, 2 battery check, 3 zero-point check, 4 simple calibration, 5 advanced calibration |
| The stock robot | 6 scripted course, 7 feel its way (touch) |
| Built back up | 8 front distance sensor (with the grip, LCD, tilt sensor, Bluetooth), 9 power and turning, 10 scanning head and heading sensor, 11 position fixes from outside, 12 ESP32 sensor head |
| Hand over to ROS 2 | 13 ROS 2, 14 beyond |

- **Similar additions are one stage with variants:** 8t (two angled sonars); 10 (IR, with
  variants 10s sonar, 10r laser, 10n no heading sensor, 10x on the stock body, 10low two low IRs);
  11 (11u UWB, 11us UWB with the front sonar, 11b beacons, 11o overhead camera); 12 (12L LiDAR,
  12low a second ToF).
- **The builds are named for their stages** (`builds.json`): stock, 8a (+ grip),
  8b (+ LCD backpack), 8, 9, 10, 10low, 12, 12 + the dart launcher. Their keys (`s1_stock`, ...)
  are the code's.
- **The tables and pages show the stage numbers;** `--stage` on the command line, the
  experiments' files and the saved results use the simulator's keys.
  `Software/Mapping/stages.py` translates both ways:

| Simulator key | Stage | | Simulator key | Stage |
|---|---|---|---|---|
| 3 | 7 | | 6, 6x, 6n, 6nx, 6s, 6r, 6low | 10, 10x, 10n, 10nx, 10s, 10r, 10low |
| 4, 4t | 8, 8t | | 4u, 6u, 6b, 6o | 11us, 11u, 11b, 11o |
| 5 | 9 | | 7, 7L, 7low | 12, 12L, 12low |

## Consequences
- Two names for one simulated stage: a simulator key appears in commands, the experiments'
  files and the saved results. `stages.json` is the one place that joins them.
- Stages 1-6 and 13-14 have no simulator key: they're about the robot, not the mapper.
