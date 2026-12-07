# 0038: The RoboNova's self-collisions, and its servos' idle current

| | |
|---|---|
| **Status** | Accepted |
| **Opened** | 2026-11-19 (split from [0023](../../../Development/Proposals/0023-self-collision-check.md)) |
| **Robots** | Humanoid/RoboNova1 |
| **Where** | On the PC |
| **Area** | Simulate; the move library (`../../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (the rules are the shared ones:
`../../../Development/Proposals/README.md`, "How a proposal goes").

## The work

Once the shared self-collision check ([0023](../../../Development/Proposals/0023-self-collision-check.md)) is built:

- [ ] **Check it catches the dart launcher** (hazard G2): it should flag `sit_down_pose` on the
  variants with the dart launcher.
- [ ] **Set `robot.json`'s `electrics.servo.idle_a`** from the measurement (about 0.05 A, not
  0.1), then queue the physics test ladder again (scheduled, never run directly: Decision 0019).

## Discussion

- 2026-11-19: split from 0023 (as it was written in `NEXT-STEPS.md`), which keeps the shared
  check; this is the RoboNova's part.
