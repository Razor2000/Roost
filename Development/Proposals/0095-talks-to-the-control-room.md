# 0095: Talks to the Control Room, a stage of its own at the end of Get it working

| | |
|---|---|
| **Status** | Done 2026-12-02 (accepted by the maintainer 2026-12-01; landed with 0093 before the first commit, the stage numbers changed once; PC-tested) |
| **Opened** | 2026-11-29 |
| **Robots** | Any (every robot and demo robot) |
| **Where** | On the PC, then at the robot |
| **Area** | The stages (`Software/stages.json`, `Software/robots.py`), the Control Room's project page, Connect and Drive, each robot's `variants.json` notes; the links are proposals 0041 and 0080's |
| **Issue** | (none yet) |

## The problem

Today a robot's link to the Control Room is woven through *Get it working*. Native program control
(stage 2) asks for "its link to the PC up" and a probe "made for the link it has". Power, Zero and
Calibrate each have one to-do list for a robot that talks back (*Connect*, live readings) and
another for one that doesn't (a native program, filmed). Matches its simulation reads the joints
back only if it talks back. So:
- getting the link working is never a step of its own, with its own test, though it's a job of its
  own (pairing, the baud, a lead, the controller's serial protocol);
- each stage has two ways to do it, and a robot gains or loses a link (the RoboNova's Current lost
  its Bluetooth module on 2026-11-29) by changing how every stage is done;
- nothing checks the link itself: how fast it is, whether it drops, whether the stop gets through.

## The idea

**Stages 1 to 7 are done with native programs, and the link gets a stage of its own straight
after them.**

- **Up to Matches its simulation, native programs only.** Each stage's program runs on the robot in
  its own language, made for how it answers (beeps, its display, or simply filmed). What it shows
  is read from the film or typed in. These are the `actions_without` lists stages 2 to 5 already
  have, used for every robot. A robot with a link may still use it here (a probe that answers over
  the link), but no stage up to 7 needs one.
- **Stage 8, Talks to the Control Room** (`talks`), in *Get it working*, `"needs": "talks_back"`:

  | | |
  |---|---|
  | **Test** | The Control Room connects to it over its link with no program change but the link's. Every joint moved from the Control Room, lying down, and read back where it can be. Every sensor's reading seen live. **ALL OFF** stops it. The link's speed (a command's round trip) and any dropouts over five minutes recorded. Drive works for a minute on the mat |
  | **Actions** | *Upload* the live probe, made for its link; *Connect*; *Probe* (every joint and sensor answers); *Readings*; *Measure* the round trip and dropouts; the stop tried; *Film*; *Confirm* |
  | **Leaves** | the link's speed and dropouts, recorded (a Sim readiness step that adds the delay to the simulation waits for 0073) |

- **Optional, and not counted when it can't be done:** a variant with no link (no add-on that talks
  back, a controller that doesn't) has stage 8 greyed, *needs a link*. It's left out of its count,
  as proposal 0093 makes the rule for every greyed stage. *Get it working* is then complete at
  stage 7. What comes after that needs Talks back (Map, Find, Runs in ROS 2) stays greyed for it,
  as now.
- **What redoes it:** an add-on that talks back, or a change to one, redoes stage 8 alone. The
  stages before it don't change with the link. Today, adding the Bluetooth module changes how
  stages 2 to 5 are done, so they're redone too.
- **The numbers:** it's stage 8, and every stage after it moves one place (Dance 9, Route 10, Map
  11, Find 12). Landed with proposal 0093, there are 18. The places that give the count or a stage's
  number change once, together: `stages.json`, `CLAUDE.md`, `Development/Glossary.md`, the Home
  tab, the docs that give a stage's number, and dated lines in Decisions 0033 and 0037. Each note's
  `"was"` keeps the old number it records.

## Why it's worth it

*Get it working* can be done by any robot, link or not, the same way. The link is tested once,
properly, with the stop included, and it's the line between "the robot runs its own programs" and
"the Control Room drives it". A robot that gains or loses a link redoes one stage, not five.

## What it would change

- `Software/stages.json`: stage 8 added (key `talks`, in the *working* phase). Stages 2 to 7: their
  native to-do list becomes the only one, and `"joints_need": "talks_back"` comes off Matches its
  simulation (its joint read-back moves to stage 8's test). Their live to-do lists move into stage
  8 or go.
- `Software/robots.py` (`fill_actions`, the done count), `Software/addons.py`'s `stages_for` (a link
  redoes `talks` alone), `Software/Control-Room/js/project.js`, `js/stages.js` and the Home tab (the
  new step and the numbers); `js/readiness.js` only once 0073 adds the `link` step.
- Each robot's `variants.json`: notes that put the link in stage 2 (the RoboNova's Probe.bas over
  the Bluetooth module) move it to `talks`. The RoboNova's gyros-head has the Bluetooth module, so it
  gets the step. Current and Stock don't, so they finish *Get it working* at stage 7.
- Tests: `Software/test_robots.py` (the step, its need, what redoes it, the count), the Control
  Room's page tests.
- `Product/Features.md`, `Development/Glossary.md`.
- **Safety:** the first time the Control Room moves the robot. Lying down, a hand near the switch,
  and the stop tried before Drive (Hazard Log: the line 0080 adds for ALL OFF, and the link-loss
  entry, which this stage's dropout test feeds).

## How we'd know it works

PC-tested: `check_all.py` passes. On the RoboNova's page, gyros-head shows stage 8 as a step, while
Current and Stock show it greyed and their *Get it working* is complete at 7 once 1 to 7 are done.
Then robot-tested by the maintainer, a variant with a link at a time, with a date.

## Open questions

None left: all four answered by the maintainer on 2026-12-01 (Discussion).

## The work

With [0093](0093-handles-and-launches-as-optional-stages.md)'s, one list for both (the stages renumbered once).

## Discussion

- 2026-11-29: written at the maintainer's request: a stage for getting communication up and working,
  after Matches its simulation, optional if a link is possible, still part of *Get it working*,
  where the robot first talks to the Control Room directly. Everything before it can be native
  programs. Goes with 0093 (how greyed stages count) and 0096 (the native programs made by the
  Control Room).
- 2026-12-01, the maintainer: accepted, before the first commit, with the open questions answered:
  the name stays **Talks to the Control Room**; the link's speed and dropouts are only recorded for
  now (the simulation using them is 0073's), so no `link` Sim readiness step yet; a controller that
  always talks back still does stages 1 to 7 by native programs (the Moveo's G-code from a plain
  terminal); Matches its simulation is judged from the film, and stage 8 runs the same script over
  the link and checks the joints read back.
- 2026-12-02: proposal [0107](0107-get-it-working-over-the-link.md) (Discussing) would change this: for a robot that talks back, stages 2 and 3 done over the link, stage 2 marking itself. Nothing here changes until it's accepted.
- 2026-12-03: proposal [0109](0109-the-link-from-stage-2-and-how-a-robot-is-driven.md) (Discussing) would change this: a link assumed from stage 2 for every robot (the link test moved there, a variant with no link held at stage 2, not greyed), and stage 8 kept as the driving test, *Driven from the Control Room*. Nothing here changes until it's accepted.
