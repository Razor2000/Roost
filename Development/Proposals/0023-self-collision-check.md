# 0023: A self-collision check

| | |
|---|---|
| **Status** | Accepted |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "Next: on the PC") |
| **Robots** | Any with a physics model; first the RoboNova1 (its part: [0038](../../Humanoid/RoboNova1/Proposals/0038-robonova-self-collision.md)) |
| **Where** | On the PC |
| **Area** | Simulate; the move library (`../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (`README.md`, "How a proposal goes").

## The work

- [ ] **A self-collision check** beside the balance check (hazard G2): MuJoCo tests every frame
  of every move, per build, for parts of the robot overlapping (not neighbouring links), and the
  Move library lists the clashes as it lists tip-overs. Shared (`Software/Simulation/physics/`
  and the Move library), reading the robot's model and builds through its `robot.json`.

## Discussion

- 2026-11-19: moved from `NEXT-STEPS.md` as it was written there.
- 2026-11-19: split: the RoboNova's part (flag `sit_down_pose` with the dart launcher, its servos'
  idle current) moved to its own proposal, [0038](../../Humanoid/RoboNova1/Proposals/0038-robonova-self-collision.md).
