# 0113: The robots' documents brought up to date

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-12-07 (written at the maintainer's request, after the software's finished proposals were taken out) |
| **Robots** | Every robot's folder; the RoboNova's most |
| **Area** | The robots' folders and the shared software's READMEs (the project) |
| **Issue** | (none yet) |

## The problem

Roost is being shared with friends ([`../../Product/Guide.md`](../../Product/Guide.md)). The software's
finished proposals were taken out on 2026-12-07, but **each robot's folder still holds its early planning**,
written before the 18 stages, variants and add-ons settled, and it reads as if it were current. A survey on
2026-12-07 found:

- **The RoboNova's 30 proposals** (`Humanoid/RoboNova1/Proposals/`): 18 still say *Accepted* from before the
  stages were renumbered and variants replaced builds (0004 to 0020, 0033, 0038; 0018's name is still
  *compass, stage 10*). Some are done, some overtaken (by 0107, 0110 and the stage pages), some still open: none
  says which. 0094 is Done and 0036 Parked, which the software's proposals no longer keep.
- **The RoboNova's `Mission/`** (`README.md`, `Addons.md`, `Stock-Robot.md`, `Strip-And-Rebuild.md`,
  `Obstacle-Course.md`): written as the plan in mid-November, with the old stage numbers and the retired word
  *build* (the Glossary's *Build: retired*); the stages themselves now live in `Software/stages.json` and its
  `variants.json` notes.
- **The RoboNova's add-on READMEs** with the old words: `Spare-Bracket-Joints` (19 places), `Battery-LiFePO4`,
  `SwivelHips`, `RoboNova-MkII-Bus-Servos`, `Compass-CMPS03`.
- **Status lines frozen at their first day** at the top of the shared READMEs: the Control Room's opens with
  *Status (2026-11-14): built; PC-tested with the demo robot...* and a paragraph of what was tried that day; the
  mapper's, the probe's, the camera's and the physics' READMEs have the same.
- **The Baja King's planning pages** (`Control.md`, `Computer-Control.md`, `Parts.md`) beside its README, and the
  arms' READMEs naming builds.
- **Each robot's README opens with its history**, not with what a new person needs: what it is, where its main
  variant has got to, and how to start with it.

## The idea

One pass over every robot's folder (and the shared READMEs' openings), robot by robot, in the same way as the
software's proposals were done:

1. **Each robot's proposals:** each one checked against the code, the changelog and its `variants.json` notes, then
   either kept (open: its status and stage numbers made right), or taken out (done, overtaken, parked or declined:
   its links made plain text, its row out of the robot's `Proposals/README.md`, the file left in git's history).
2. **Each robot's `Mission/`:** what's still the plan kept and brought to the 18 stages and variants; what's history
   (the plan as it was in November) taken out, with a line in its README saying where it went; what the stages now
   say (`Software/stages.json`, the variant's notes) linked, not copied (say each fact once).
3. **The old words** (build, sensor stages, the old stage numbers) replaced with the Glossary's, in every robot's
   folder and the shared READMEs.
4. **Status lines:** each README's first lines say what it is and its status today in the project's words, and the
   record of what was tried on one day moves to the changelog, where it already is.
5. **Each robot's README opens the same way:** what it is, a photo, where its main variant is now (the robot table's
   line), how to start (the hosted copy for a robot in the Roost; *Add a robot* for a new one), then its history.

## Why it's worth it

A friend opening a robot's folder sees what's true now and what's next, not a plan from November. The robots'
proposals lists go back to saying what's actually open, which `NEXT-STEPS.md` and each robot's next step depend on.

## What it would change

- **A robot's own:** each robot's `Proposals/`, `Mission/`, add-on READMEs and README (the RoboNova's first, then
  the RoboZak, the arms, the Baja King, the spider).
- **Shared:** the openings of `Software/Control-Room/README.md`, `Software/Mapping/README.md`,
  `Software/Control-Room/Robot-Probe/README.md`, `Software/Control-Room/Robot-Camera/README.md` and
  `Software/Simulation/physics/README.md`.
- No code, no data, no generated file (the robot table in the root README is generated: untouched).
- Decisions: none reversed. Decision 0053 (proposals only for features) is why the robots' finished ones can go.
- **Safety:** none. Hazard notes in a README (the dart launcher, the power test's falls) stay word for word.

## How we'd know it works

- `check_all.py --docs` passes (links and file names), and each robot's `Software/checks.py` still passes.
- No *build* (in the retired sense), *sensor stage* or pre-2026-12-01 stage number left in the robots' folders
  outside the changelog and the decisions (a grep, listed in the proposal when it's done).
- Each robot's `Proposals/README.md` lists only Discussing, Accepted and In progress proposals, and each of those has
  the right stage numbers.

## Other ways

- **An `Archive/` folder in each robot's folder:** keeps the history beside the work, but it's still in the way
  of a new reader; git already keeps it (the maintainer chose taking out over archiving on 2026-12-07).
- **Only the RoboNova:** the others are small; doing them in the same pass costs little.

## Open questions

1. The RoboNova's 18 old *Accepted* proposals: decided one by one with the maintainer (keep, take out), or taken out
   where the changelog shows them done and only the rest brought to the maintainer?
2. The RoboNova's `Mission/` pages are the series' story as planned: keep any as history for the films
   (`Mission/Filming.md`), or take them all out once what's current is elsewhere?

## The work

Written once it's Accepted.

## Discussion

- 2026-12-07, the maintainer: further cleanup of the robots' documents, after the software's finished proposals.
