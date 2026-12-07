# 0015: The LCD backpack

| | |
|---|---|
| **Status** | Accepted |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "Next: on the robot") |
| **Robots** | Humanoid/RoboNova1 |
| **Where** | On the robot |
| **Area** | The robot's add-ons; variants (`../../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (the rules are the shared ones:
`../../../Development/Proposals/README.md`, "How a proposal goes").

## The work

- [ ] **LCD backpack** (`Humanoid/RoboNova1/3D-Models/LCD-Backpack/`): measure the LCD with
  calipers, and the back cover's bottom screws, set the sizes, pick the fixing (clips, screws or
  strap), print the tray and bezel (and the plate, for clips), weigh it, and put its weight in
  its add-on's `addon.json` (`../Addons/LCD-Display/`).

## Discussion

- 2026-11-19: moved from `NEXT-STEPS.md` as it was written there.
- 2026-11-19: moved from `Development/Proposals/` into this robot's folder, which now holds its
  proposals (the shared list keeps only the software's). Its number stays.
- 2026-11-25, Claude (at the maintainer's request): the design gained two fixings besides the
  strap, using the back cover's two bottom screws (lengthened) and two new ones at its top:
  screws (four lugs on the case), or clips (a plate stays screwed on; the case hooks on at the
  top and snaps on at the bottom, off without tools). The step above now includes picking one.
