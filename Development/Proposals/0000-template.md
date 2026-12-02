# NNNN: A short name for the feature

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | YYYY-MM-DD |
| **Robots** | Which robots it's for (or "any") |
| **Area** | Which part of the product (`../../Product/Features.md`): Control Room, mapping, simulation, programming, a robot's folder, the project |
| **Issue** | The GitHub issue, once there is one |

Copy this file to the next free number (`Development/Proposals/README.md` says how): here for
the software, or into the robot's own `Proposals/` for work on one robot (then the `../../` paths
below become `../../../`). Delete any section that doesn't apply.

## The problem

What's hard, slow, missing or risky today, and for whom (the maintainer, someone with their own
robot, a viewer of the series). One paragraph.

## The idea

What would be built, as someone using it would see it: the page or command, what they do, what
they get. A sketch or a list of steps is fine.

## Why it's worth it

What it makes possible; which stage or mission step it helps (`../../Mission/`).

## What it would change

- **Shared or a robot's?** What goes in `Software/` (works for any robot) and what in a robot's
  folder, reached through its `robot.json`.
- Files, pages and tabs added or changed (and so `../../Product/Site-Map.md`).
- Existing decisions it touches (`../Decisions/`): read them first.
- **Safety:** new hardware, power or moving parts? Then `../Hazard-Log.md`.
- Anything from someone else (code, models, media): its licence (`../../THIRD-PARTY.md`).

## How we'd know it works

The tests (`../Testing.md`), and what would be PC-tested, simulated or robot-tested.

## Other ways

What else was considered, including doing nothing, and why not.

## Open questions

- Things to settle before it's Accepted.

## The work

The steps, as a checklist, in order: added when it's Accepted (or at once, for a planned task).
Each step is marked **settled**, **needs judgement** or **the maintainer's** (`README.md` says
what each means). A settled step names its files and its done-test, so it can be done alone:

- [ ] **A short name:** what to do, in a sentence or two.
  *Settled.* Touches: the files it changes. Done when: `check_all.py` passes, and (if it has
  one) its own test.
- [ ] **Another step:** ... *Needs judgement* (what's still to be worked out).
- [ ] **A step on the robot:** ... *The maintainer's.*

## Discussion

- YYYY-MM-DD, who: what was said or agreed.
