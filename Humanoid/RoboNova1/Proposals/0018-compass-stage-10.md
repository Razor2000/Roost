# 0018: A compass, for mapping and finding (stages 11 and 12)

| | |
|---|---|
| **Status** | Accepted |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "Next: on the robot") |
| **Robots** | Humanoid/RoboNova1 |
| **Where** | On the robot |
| **Area** | The robot's add-ons; stages (`../../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (the rules are the shared ones:
`../../../Development/Proposals/README.md`, "How a proposal goes").

## The work

- [ ] **A compass for Map and Find (stages 11 and 12), if staying on the stock controller:** the CMPS14
  (`Humanoid/RoboNova1/Addons/Compass-CMPS03/`). Bench-test `compass.bas` first, then add the I2C
  read and an `H` line to `Mapping-Robot.bas`. Skip it if the ESP32 head (BNO085) is coming soon.
  It needs no firmware change; only if hand-driven I2C proves unreliable is i-Bot's
  second-I2C-port build worth weighing, against Decision 0004.

## Discussion

- 2026-11-19: moved from `NEXT-STEPS.md` as it was written there.
- 2026-11-19: moved from `Development/Proposals/` into this robot's folder, which now holds its
  proposals (the shared list keeps only the software's). Its number stays.
