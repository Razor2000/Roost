# 0009: The Control Room and the first mapping run with the real robot

| | |
|---|---|
| **Status** | Accepted |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "Next: on the robot") |
| **Robots** | Humanoid/RoboNova1 |
| **Where** | On the robot |
| **Area** | Drive and map (`../../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (the rules are the shared ones:
`../../../Development/Proposals/README.md`, "How a proposal goes").

## The work

- [ ] **Try the Control Room with the real robot:** `serve.py`, `Mapping-Robot.bas` on the robot,
  connect over Bluetooth, drive it from Direct control, then let it map arena E (the Control
  Room's modules have only run with the demo robot).
- [ ] **First mapping run:** a Bluetooth terminal by hand (`?`, `R`, `W`), then
  `run_robot.py --port COMn` in arena E. Set `SENSOR` / `DIST_PORT` / `HAS_PAN` in
  `Mapping-Robot.template.bas` first.

## Discussion

- 2026-11-19: moved from `NEXT-STEPS.md` as it was written there.
- 2026-11-19: moved from `Development/Proposals/` into this robot's folder, which now holds its
  proposals (the shared list keeps only the software's). Its number stays.
