# 0032. 21 stages shared by every robot, in four phases; each robot keeps only its notes; partly reverses 0030

**Date:** 2026-11-20 · **Status:** Accepted (with proposal 0043); partly reversed by [0033](0033-variants-from-add-ons.md)

## Context
Decision 0030 made two lists: **phases**, shared, named and passed in any order, and **stages**,
each robot's own, numbered, each passing one or more phases. On 2026-11-20 the phases were
reworked, a few at a time, until every robot had exactly one stage per phase, in the same order:
21 each, the RoboNova included (Better power and Better body, Matches its simulation, Finds its
limits, heading before sees ahead, the RoboNova's LiFePO4 and SwivelHips split between them).
From then on the two lists said the same thing twice, and the rules written for robots that
differ (a stage passing two phases, a robot's own stage, Handles things last before Hand over)
had almost nothing left to check. The four groups the phases came in had no word of their own.

## Options
1. **Keep 0030 as it is:** two words, and every robot's stages file a copy of the phase list.
2. **One word, "phase":** the 21, numbered, with each robot's notes on them. "Stage" goes, from
   about 1,800 places.
3. **One word, "stage", for the 21; "phase" for the four groups:** the 21 shared, numbered 1-21,
   in four phases; each robot keeps its notes on each stage.

## Decision
Option 3 (the maintainer's).

- **A stage** is one of the 21 steps every robot goes through, numbered by its place in
  `Software/stages.json`, each with its name and a test worded for any robot. Shared.
- **A phase** is one of the four groups: Get it working (1-8), Use it (9-15), Use it advanced
  (16-18), Hand over (19-21).
- **Each robot keeps only its notes**, in its folder (`stage-notes.json`, robot.json's
  `"paths"`: `"stage_notes"`): for a stage, how it does it, its build, its status and date, a note.
  A stage with no note is not started.
- **"Now"** is a robot's first stage not robot-tested.
- **No stage of a robot's own.** Work no stage covers is a note on the nearest stage, or a
  proposal for a new shared stage. A stage done better again later (the ESP32 head's scan) is a
  note on that stage.
- The stage numbers are the ones every robot already had, so no number shown anywhere changes;
  variants keep their letters (13x, 14low, 19L).
- **The simulator's keys stay** (Decision 0025); the file mapping them to the numbers shown is
  `Software/Mapping/sim-stages.json`.

**Reverses part of 0030:** phases named, not numbered, in any order; stages each robot's own,
passing one or more phases; the Handles-things-last rule. 0030's other parts stand: every robot
has its list from the start, a filmed session belongs to one stage, builds and variants are
unchanged.

## Consequences
- One list to learn, film and compare: "stage 6, calibrate" is the same on every robot.
- A robot's file holds only what's its own; `check_all.py` checks notes are on real stages,
  none on a stage not for its kind, with the project's status words.
- **Every robot goes through the stages in the same order.** A robot that really needs another
  order, or a stage that's its alone, needs a new decision (it's what 0030 allowed).
- A stage has one status per robot: a stage only partly done stays at its best status, with a
  note saying what's left.
- "Phase" in the mapper's code (the explorer's route, explore, home) is a different thing, and
  the Glossary says so.
- 0030's status is "Accepted; partly reversed by 0032".
