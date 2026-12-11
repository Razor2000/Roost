# 0042. A Get it working stage passes only when its Sim readiness does; Talks back changes how

**Date:** 2026-11-26 · **Status:** Accepted (with proposal 0061); replaced by [0056](0056-statuses-from-information-and-a-folder-for-every-variant.md)

## Context

Proposal 0061 reworks Get it working's first stages: Switch on, Native program control, Power,
Zero, Calibrate. Each gets a to-do list and the Sim readiness it must leave. Some robots can't send
anything to the PC while their program runs (the stock RoboNova). Several of the choices involved
could be wanted the other way later.

## Options

- **What a stage needs to pass:** the person's word alone (the ✎ status editor, as before), or
  **its Sim readiness rows met as well (chosen)**: a stage can't pass on guesses.
- **What meets a row:** the step's state in Sim readiness (circular: a value counts as measured
  once its stage is robot-tested), or **the values themselves, each recorded as measured or
  documented in the body drawing (chosen)**.
- **Zero and Calibrate:** one stage, or **two (chosen, the maintainer)**: they leave different
  things, a re-zero shouldn't reopen a calibration, and joining them would renumber 5 to 16.
- **A robot that doesn't talk back:** a link required before stage 2, or **its own to-do lists
  (chosen, the maintainer)**: a show-me probe of beeps and moves, checks by eye and on film,
  ticked by the person; stage 7 on film alone, without the joints' read-back.
- **Where Talks back comes from:** a setting on each variant, or **worked out from its controller
  and add-ons (chosen)**, so it can't disagree with what's fitted. It can be turned off for a
  session, never on without a link.
- **Power:** a set test supply and limit, or **the person's choice of supply, the stage finding the
  most it can draw by ramping up slowly (chosen, the maintainer)**.

## Decision

The maintainer, 2026-11-26: proposal 0061 accepted as discussed. A Get it working stage is marked
robot-tested by the person (its done button, or the status editor), and only once every Sim
readiness row it `"leaves"` is met by recorded values. `check_all.py` flags one that isn't (not
the demo robots: Decision 0035). **Talks back** (the maintainer's name), worked out from the
controller and add-ons, chooses each stage's to-do list.

## Consequences

- Sim readiness fills in stage by stage, and a robot's simulations can't reach *good* by passing
  stages with guessed numbers.
- Every value a stage needs has to be typed in somewhere, with how it was got (0059's Measure
  dialog, extended to the overall size, the power and the zeros).
- A robot that doesn't talk back can get through Get it working on film. Map, Find and Runs in ROS
  2 say they need Talks back.
- To reverse: drop `"leaves"` from `stages.json` and `test_leaves.mjs`. The rows can stay on the
  page as advice.
