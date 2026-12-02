# 0025: The arms: a G-code driver and their moves

| | |
|---|---|
| **Status** | Accepted |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "Next: on the PC") |
| **Robots** | Any arm; first Arm/Moveo and Arm/Thor (their parts: [0039](../../Arm/Moveo/Proposals/0039-moveo-on-the-g-code-driver.md), [0040](../../Arm/Thor/Proposals/0040-thor-on-the-g-code-driver.md)) |
| **Where** | On the PC |
| **Area** | Drive; moves and programs (`../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (`README.md`, "How a proposal goes").

## The work

- [ ] **The arms (series 2, `Mission/Arms.md`):** a **G-code driver** for both firmwares
  (Marlin, as on the Moveo; the GRBL fork, as on the Thor) so Direct control can jog each axis
  and send an arm's basic moves (`Arm/*/moves.json`).
- [ ] **Forward and inverse kinematics from a URDF**, and reach and collision checks, for any arm
  (`Software/Arm/`), each arm's facts read through its `robot.json`.
- [ ] **Split the roboBASIC move tools and the static balance check**
  (`Humanoid/RoboNova1/Software/Simulation/moves/`) into a shared engine and the RoboNova's data.

Each arm's own facts (axis letters, units per degree, real joint limits and directions, its first
"touch this point" test) are its own proposal, in its folder.

## Discussion

- 2026-11-19: moved from `NEXT-STEPS.md` as it was written there.
- 2026-11-19: split: each arm's own part moved to its folder, [0039](../../Arm/Moveo/Proposals/0039-moveo-on-the-g-code-driver.md)
  (the Moveo) and [0040](../../Arm/Thor/Proposals/0040-thor-on-the-g-code-driver.md) (the Thor); this keeps the shared driver and engines.
