# 0040: The Thor on the G-code driver

| | |
|---|---|
| **Status** | Accepted |
| **Opened** | 2026-11-19 (split from [0025](../../../Development/Proposals/0025-arms-g-code-driver.md)) |
| **Robots** | Arm/Thor |
| **Where** | On the PC and the arm |
| **Area** | Drive; moves and programs (`../../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (the rules are the shared ones:
`../../../Development/Proposals/README.md`, "How a proposal goes").

## The work

Once the shared G-code driver ([0025](../../../Development/Proposals/0025-arms-g-code-driver.md)) is built,
for this arm (the GRBL fork, `Firmware/grbl-thor/`):

- [ ] **Its real joint limits and directions,** when it's built, into its drawing (`body.json` `"limit_deg"`).
- [ ] **"Touch this point"** as its first test.

## Discussion

- 2026-11-19: split from 0025 (as it was written in `NEXT-STEPS.md`), which keeps the shared
  driver; this is the Thor's part.
