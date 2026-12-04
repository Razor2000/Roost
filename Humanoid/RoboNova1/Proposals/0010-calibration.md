# 0010: Run and film the calibration

| | |
|---|---|
| **Status** | Accepted |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "Next: on the robot") |
| **Robots** | Humanoid/RoboNova1 |
| **Where** | On the robot |
| **Area** | Simulation; the robot's profile (`../../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (the rules are the shared ones:
`../../../Development/Proposals/README.md`, "How a proposal goes").

## The work

- [ ] **Run and film the calibration routine** (`Humanoid/RoboNova1/Mission/Calibration.md`), and
  bring the video or photos back **on Wi-Fi** to have them read: the numbers go into
  `joint_map.csv`, `RoboNova.scad`, `robonova1.json` (step spread, turn error) and the sensor
  curves in `rnmap/protocol.py`, the physics' `loaded` in `robot.json`, and the servos' loaded
  speed (`LOADED`, assumed 2/3 of no-load). Then the balance check and `run_sim.py --compare`
  again. Every simulated ranking is provisional until then.

## Discussion

- 2026-11-19: moved from `NEXT-STEPS.md` as it was written there.
- 2026-11-19: moved from `Development/Proposals/` into this robot's folder, which now holds its
  proposals (the shared list keeps only the software's). Its number stays.
- 2026-12-04: proposal [0110](../../../Development/Proposals/0110-calibrate-after-the-link.md) (Accepted 2026-12-04) changes what this films: the walks, turns and speed only, with the joint map and the sensors found over the link.
