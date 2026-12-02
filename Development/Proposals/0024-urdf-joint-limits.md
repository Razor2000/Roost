# 0024: Fix the URDF's joint limits

| | |
|---|---|
| **Status** | Accepted |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "Next: on the PC") |
| **Robots** | Any (the shared URDF engine); its first use is the RoboNova1's URDF |
| **Where** | On the PC |
| **Area** | Simulate (`../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (`README.md`, "How a proposal goes").

## The work

- [ ] **Fix `generate_urdf.py`'s joint limits** (±90° round the servo's centre, not the model's
  zero) and regenerate the URDF.

## Discussion

- 2026-11-19: moved from `NEXT-STEPS.md` as it was written there.
- 2026-11-19: kept in the shared list when the robots' proposals moved to their folders: the work is
  a shared engine, which the RoboNova is only the first to use.
