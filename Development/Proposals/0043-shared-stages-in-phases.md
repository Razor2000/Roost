# 0043: 21 stages shared by every robot, in four phases, with each robot's notes

| | |
|---|---|
| **Status** | Done (2026-11-20; accepted by the maintainer the same day) |
| **Opened** | 2026-11-20 |
| **Robots** | Any |
| **Where** | On the PC |
| **Area** | The project; every robot's folder; the Control Room's Home tab and a robot's ✎ dialog |
| **Issue** | (none yet) |

## The problem

Decision 0030 gave the project two words: **phases** (21 shared capabilities, named, in any
order, in four groups) and **stages** (each robot's own, numbered, passing one or more phases).
On 2026-11-20 the phases were reworked until every robot has exactly one stage per phase, in the
phases' order: 21 each, the RoboNova included. Now the two lists say the same thing twice:

- every stage number is its phase's place in the list, on every robot;
- each robot's `stages.json` repeats the phase list, and `check_all.py` has to check that it
  still matches;
- the rules written for stages that differ (a stage passing two phases, a robot's "own" stage,
  Handles things last before Hand over, "a phase sits at its first stage") have nothing left to
  do, or only one case each (the RoboNova's ESP32 head also scans around).

And the four groups, which are what you'd say on film ("we're in Use it now"), have no word of
their own.

## The idea

**Swap what the words name, so each names one thing:**

- **A stage** is one of the **21 steps every robot goes through**, numbered 1-21 in order, each
  with its name and general test: stage 1 Bring-up ... stage 6 Calibrate ... stage 21 Beyond.
  Shared by every robot.
- **A phase** is one of the **four groups** of stages: **Get it working** (1-8), **Use it**
  (9-15), **Use it advanced** (16-18) and **Hand over** (19-21).
- **Each robot's notes on each stage**: how it does it, its build, status and date, anything
  else. That's the only list a robot keeps.

| | Today | Proposed |
|---|---|---|
| The shared list | `Software/phases.json`: 21 phases, named, in 4 groups | **`Software/stages.json`**: 21 stages, numbered, in 4 phases (the same content, renamed) |
| The four groups | "groups" (no word in the Glossary) | **phases** |
| A robot's own part | `stages.json`: 21 stages, each with a number, a title, the phases it passes, a build, status, date, note | **`stage-notes.json`**: for each stage it has something to say about: `how` (today's title), `build`, `status`, `date`, `note`. A stage with no entry is "not started" and reads as the shared test |
| What's next for a robot | its first stage not robot-tested | the same |
| Variants (13x, 14low, 19L) | a stage number with a letter | the same |
| A filmed session | belongs to one stage | the same |
| Work no stage covers | a stage of its own (`"own": true`; none today) | a note on the nearest stage, or a proposal for a new shared stage |
| A stage done again later | a later stage names that phase again (the ESP32 head's 360° scan) | a note on that stage ("better again with the ESP32 head, 19L") |

**The stage numbers don't change** (stage 14 is today's stage 14 on every robot), so the
thousands of places that say "stage 14", "14low" or "stages 1-10" stay right. What changes is
the other word: the places that say "phase" for one of the 21 (about 640 today) say "stage", and
"group" becomes "phase".

## Why it's worth it

- One list to learn, show and film: "stage 6, calibrate" means the same on every robot, and
  "the Use it phase" names a part of the series.
- Each robot's file shrinks to what's really its own (how it does each stage, and where it is).
- Fewer checks: no list copies to compare, no ordering rules.
- The smaller change of the two ways to get to one word: "stage" is already in about 1,800
  places with the right numbers.

## What it would change

- **Shared or a robot's?** The list is shared (`Software/stages.json`); the notes are the
  robot's (`stage-notes.json` in its folder, named in `robot.json`'s `"paths"` as
  `"stage_notes"`, as the stages file is today).
- **Software:** `Software/robots.py` (`phases()` becomes `stages()`, the shared list;
  a robot's notes merged onto it; `now()`, `track()`, `problems()` simplified; the
  phase-status rules go, as a stage has one status), `Development/check_all.py`,
  `Development/make_robot_table.py` (README's robot table, by phase), the Timeline and sessions
  generators.
- **The simulator's file:** `Software/Mapping/stages.json` (the simulator's keys and the stage
  each is shown as) clashes with the new shared file's name: it becomes
  `Software/Mapping/sim-stages.json`. Its keys (`6`, `6low`, `7L`, Decision 0025) stay inside the
  code and the saved results, so no experiment reruns. Its `"phases"` lists become the stages
  each key simulates.
- **The Control Room:** Home's track (`js/phases.js` becomes `js/stages.js`; the track drawn by
  phase, the four groups), the robot's ✎ dialog (the **Stages** card edits the robot's notes:
  `js/stagesedit.js`, `serve.py`'s save), `home.json`'s steps (already one per group).
  `Product/Site-Map.md` and `Product/Features.md`.
- **Data:** every robot's `stages.json` turned into `stage-notes.json` by a one-off script (its
  stages are already one per shared stage, in order).
- **Words:** `Development/Glossary.md` (**stage** and **phase** swapped round as above; variant,
  session and step unchanged), `CLAUDE.md`'s line on phases and stages, and the docs that say
  "phase" for one of the 21. The changelog, the decisions and finished proposals keep their old
  words.
- **Decisions:** **reverses part of 0030** (21 named phases; stages each robot's own, passing
  several phases). A new decision record says so, and 0030 becomes "Accepted; partly reversed by
  00NN". It ends up close to 0025's first shape (numbered stages in groups), now shared by every
  robot.
- **Safety:** none (no hardware).

## How we'd know it works

- PC-tested: `check_all.py` passes; `test_robots.py` checks every robot's notes name only real
  stages, with the project's status words (robot-tested with a date), and that "now" is the
  first stage not robot-tested; Home shows the same tracks as before (same numbers, statuses and
  "now" for every robot); the ✎ dialog's Stages card saves and refuses what the checks refuse.
- The generated files (README's robot table, the tables, the Timeline, the sessions) come out
  the same apart from the words.

## Open questions

1. **The robot's file:** `stage-notes.json` (recommended), or keep `stages.json` in the robot's
   folder with the new shape (the shared list would then be the only `Software/stages.json`).
2. **Work no stage covers**, if one comes up: a note on the nearest stage, or a proposal for a
   new shared stage. Keep `"own"` for that case, or drop it? *Recommended: drop it.*
3. **The phases' names:** keep Get it working, Use it, Use it advanced, Hand over?

## The work

- [x] A decision record reversing that part of 0030: [0032](../Decisions/0032-shared-stages-in-phases.md).
- [x] `Software/stages.json` (from `Software/phases.json`); `Software/Mapping/sim-stages.json`;
      each robot's `stage-notes.json` from its `stages.json` by a one-off script; `robot.json`
      paths.
- [x] `robots.py`, `check_all.py` and the generators; their tests.
- [x] The Control Room: Home, the ✎ dialog's Stages card; `test_home.mjs`, `test_serve.py`.
- [x] The words: the Glossary, `CLAUDE.md`, the docs that say "phase" for one of the 21.
- [x] `Product/Features.md`, `Product/Site-Map.md`, `CHANGELOG.md`.

## Discussion

- 2026-11-20, the maintainer: with a standard list that every robot goes through, in the same
  order, the project doesn't need two words for it: the standard list, with each robot's notes.
- 2026-11-20, the maintainer: **phases for the 4 groups, and stages for the 21 steps.** (This
  replaces the first draft, which kept "phase" for the 21 and dropped "stage".)
- 2026-11-20, the maintainer: "Accept and build", with the recommended answers: the robot's file
  is `stage-notes.json`, there's no stage of a robot's own, and the phases keep their names. Built
  the same day (PC-tested): `check_all.py` passes apart from the saved simulation results, which
  were already out of date before this.
