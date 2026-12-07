# 0113: The robots' documents brought up to date

| | |
|---|---|
| **Status** | Done 2026-12-07 (accepted by the maintainer the same day) |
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

1. ~~The RoboNova's 18 old *Accepted* proposals: decided one by one, or taken out where done?~~ Answered by the
   survey (2026-12-07): none of the 18 has a step ticked, so none is shown done: all are kept, their stage numbers
   and words brought up to date. Only 0094 (Done) and 0036 (Parked) are taken out.
2. The RoboNova's `Mission/` pages are the series' story as planned: keep any as history for the films
   (`Mission/Filming.md`), or take them all out once what's current is elsewhere?

## The work

- [x] **The robots' finished proposals out** (2026-12-07): the RoboNova's 0094 (Done) and 0036 (Parked), their files to the Recycle
  Bin, their rows out of its `Proposals/README.md`, links to them made plain text; the other robots' (0026, 0039, 0040,
  0044) are all open: kept. *Settled.* Touches: `Humanoid/RoboNova1/Proposals/`. Done when: `check_all.py --docs`
  passes and no file links to them.
- [x] **The old words out** (2026-12-07: the stage numbers by name in the RoboNova's `Mission/`, add-ons and
  proposals, *Bring-up*, the old sensor stages 14 and 19, and `builds.json` in five places; *build* left where it's
  plain English: the build pack, a firmware or program build, the spare-bracket joints' builds): *build* in the retired sense, *sensor stage*, and stage numbers from before 2026-12-01, in
  every robot's folder and the shared READMEs (outside the changelog, the decisions and the timeline, which are history),
  each replaced by the Glossary's word or today's stage (by its name, not only its number). *Needs judgement* (each place
  read: some are history, some a part's name).
- [x] **Frozen status lines** (2026-12-07; the Control Room's first day kept at the end of its README): the first lines of the Control Room's, the mapper's, the probe's, the camera's and the
  physics' READMEs say what each is and its status today; the day's record of what was tried left to the changelog.
  *Needs judgement.*
- [x] **Each robot's README opens the same way** (2026-12-07, the six real robots: one *New here?* line opening it on
  the hosted copy, the robot table and the guide): what it is, where its main variant is now, how to start; then its
  history. *Needs judgement.*
- [x] **The RoboNova's `Mission/`** (2026-12-07, the maintainer: "bring them up to date"): the README's arc in
  the four phases, its status pointing at `variants.json`, its variants as they are (Current without the dart launcher);
  `Addons.md` by what each group does, which variant has each part, the results linked, not copied; the obstacle
  course's elements on today's stages; `Stock-Robot.md` and `Strip-And-Rebuild.md` brought to Current and gyros-head;
  the old variant names (sensors, head, esp32, power-hips) gone from `Mapping.md`, `Positioning.md` and the add-ons;
  the RoboNova README's phase table to the 18 stages. kept, brought to the 18 stages, or taken out. *The maintainer's* (question 2). Also its `Obstacle-Course.md` table's *Stage* column (1-2, 2, 4), still
  in the old scheme.

## Discussion

- 2026-12-07, the maintainer: further cleanup of the robots' documents, after the software's finished proposals.
- 2026-12-07, the maintainer: "accept proposal 0113 and start the robot cleanup".
- 2026-12-07, the maintainer (question 2): the `Mission/` pages brought up to date, not taken out.
