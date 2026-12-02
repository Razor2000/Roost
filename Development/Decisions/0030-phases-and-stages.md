# 0030. Phases shared by every robot, named; stages each robot's own, numbered; amends 0025

**Date:** 2026-11-19 · **Status:** Accepted (with proposal 0037); partly reversed by [0032](0032-shared-stages-in-phases.md)

## Context
Decision 0025 set **stages 1-14 in four groups** in `Software/Mapping/stages.json`. They were
written for the RoboNova, but they're kept in a shared engine, and the home page (proposal
0037) needs every robot's life drawn on the same track, with where each one is now.

Read as a list for every robot, the 14 stages are three different things:
- **Stages 1-7 are general.** Every robot needs a bring-up, a power check, a zero-point check,
  calibration, a scripted run and reacting with only what it came with. Only how each robot does
  them differs: the RoboNova's servo zero points, the Moveo's home pose set by hand, the Thor's
  homing, and the Baja King's steering centre and throttle neutral are all the same check.
- **Stages 8, 10, 11 and 12 are mostly sensor make-ups**, in the RoboNova's order of work.
  Stage 8 bundles a distance sensor with a tilt sensor, Bluetooth, the grip and the LCD; stage
  10 joins a heading sensor to a scanning head. Another robot gets these at different times,
  or not at all: a car may get its heading before it sees ahead, and an arm never needs a
  position fix from outside. The hardware is already a **build** (`builds.json`, Decision
  0014), and a different sensor for the same job is already a **variant** (Decision 0018).
- **Stage 9 is the RoboNova's own body upgrade** (LiFePO4 and hip yaw).

Mapping, simulating and filming happen in every phase rather than being steps of their own.
Every sensing step is shown by mapping with what the robot has, simulated where there's a
model, and filmed where there's a camera. A filmed **session** is one run of a stage's program;
its **steps** are found in the video (`Software/Filming/`).

## Options
1. **One shared list of stages for every robot:** today's 14, reworded to fit any robot. One
   numbering, but 8-12 stay the RoboNova's build order and the sensor bundles would have to be
   pulled apart anyway. Every other robot gets the RoboNova's list with holes in it.
2. **A few shared phases (the four groups), with each robot's own stages inside them.** Each
   robot keeps its own detail, but the shared checks are hidden: every robot writes its own
   zero-point and calibration stages under its own numbers. Four boxes are too coarse to show
   progress or to compare robots.
3. **Six phases from the mission's verbs** (learn, describe, simulate, drive, map, ROS 2),
   with stages only for some robots. These are the mission's words, but they mix things done
   once with things done in every phase (simulate, map), and they're a second numbering
   overlapping the stages.
4. **Many shared phases, one per capability, named rather than numbered.** Each robot's stages
   are numbered in its own order and say which phases they pass. Sensor hardware stays in
   builds and variants.

## Decision
Option 4.

- **A phase is a capability every robot works towards, with a general test** worded for any
  robot ("every joint at its zero, or homed; left matches right"). The phases are shared, in
  three groups, and each says which kinds of robot it applies to. They live in
  **`Software/phases.json`**, a new file at the top of `Software/` because the phases belong to
  every robot, not to the mapper.
- **Phases are named, not numbered:** a key and a name (`zero`, "Zero"; `heading`, "Knows its
  heading"). A robot shows them in the order it passes them, so numbers would read out of order,
  and they'd be a second numbering beside the stages.
- **A stage is a robot's own**, numbered in that robot's order. It is the robot's way through
  one or more phases: its program, its filmed sessions, its build and its pass mark, with its
  status word and date. **Anything particular to one robot or kind is a stage, not a phase:**
  its own ways of moving (take-off and landing, gaits, getting up) are its stages under Its
  moves, and a body upgrade with no shared phase is that robot's own extra.
- **A filmed session belongs to exactly one stage.**
- **A robot's stages live in its folder**, in a stages file named in its `robot.json` under
  `"paths"`. They aren't kept inside `robot.json`, because any change there marks the physics
  results out of date. "Where a robot is now" is its first stage not yet robot-tested;
  variants don't count towards it (a stage is robot-tested when its own build is). The stages
  file is the source of each stage's status and date; the Timeline reads them from it.
- **Every robot has a stages file from the start.** `Software/robots.py` refuses a robot folder
  without one, so a physical robot can't be added without its stages, and each simulated example
  (car, hexapod, quadcopter) has one beside its profile.
- **Handles things is every robot's last stage before Hand over**, the dart launcher included.
  A phase sits on a robot's track at its first stage; a later stage may pass it again (the
  RoboNova's 14 scans around better, with 14L), so the rule is checked on first stages.
- **A phase's status is worked out from the stages that name it:**
  - robot-tested (with a date) when all of them are;
  - otherwise the best of simulated, PC-tested or not started among the stages not yet
    robot-tested, with a count when some are ("simulated; 1 of 3 stages robot-tested");
  - "not for this robot" when the phase doesn't apply to its kind.
- **Builds and variants are unchanged:** the hardware a stage needs, and a different sensor for
  the same job.
- **The phases to start from** are the fourteen agreed in proposal 0037 ("The base phases"),
  in three groups (Bring-up includes running untethered and knowing its tilt, where they apply):

| Group | Phases |
|---|---|
| Get it working | Bring-up, Power, Zero, Calibrate, Its moves |
| Use it | Scripted, Sees ahead, Knows its heading, Scans around, Knows where it is, Handles things |
| Hand over | Thinks on board, ROS 2, Beyond |

  The list itself is data, and can grow or change without a new decision record. This record
  is about how phases and stages relate.

**Amends 0025, doesn't reverse it.** The RoboNova keeps stages 1-5; its four groups give way
to the phases' three, so there is one grouping everywhere. Two
new stages, Its moves (6) and Handles things (13), make its stages 1-16; the rest move up. Its
stage list moves from `Software/Mapping/stages.json` into its own folder, and each stage gains
the phases it passes:

| RoboNova stage (was) | Phases |
|---|---|
| 1 Bring-up | Bring-up |
| 2 Battery check | Power |
| 3 Zero-point check | Zero |
| 4, 5 Simple and advanced calibration | Calibrate |
| 6 Its moves (new: the rebuilt moves, Decision 0027, proposal 0004) | Its moves |
| 7 Scripted course (6) | Scripted |
| 8 Feel its way, touch (7) | (its own extra) |
| 9 Front distance sensor, with the LCD, tilt sensor, Bluetooth (8) | Bring-up, Sees ahead |
| 10 Power and turning (9) | (its own extra) |
| 11 Scanning head and heading sensor (10) | Knows its heading, Scans around |
| 12 Position fixes from outside (11) | Knows where it is |
| 13 Handles things (new: the grip, then the dart launcher) | Handles things |
| 14 ESP32 sensor head (12) | Thinks on board (and Scans around, with 14L) |
| 15 ROS 2 (13) | ROS 2 |
| 16 Beyond (14) | Beyond |

Variants move with their stage (8t to 9t, 10s to 11s, 11u to 12u, 12L to 14L, and so on).

**The simulator's keys stay in `Software/Mapping/stages.json`** (`"sim"`), unchanged, as 0025
decided. Each key also gets the phases its sensors give. The simulator's stages are used by
every mapper profile (the car, spider and quadcopter examples too), so their results can be
shown by phase as well as by the RoboNova's stage numbers.

## Consequences
- Every robot lines up on the same named phases on the home page, so the robots can be
  compared ("Zero" robot-tested on the RoboNova, not started on the Moveo), while each keeps
  its own stages, order and hardware.
- No simulator key changes, so no experiment needs running again and no saved result goes
  stale. Only the numbers shown move (key 3 shows 8, key 4 shows 9, ..., key 7 shows 14), and
  the tables are rewritten from the saved runs. Docs that name RoboNova stages from 6 on are
  updated to the new numbers; pages and tables gain phases where they show them.
- Two files to keep in step: the shared `Software/phases.json` and each robot's stages file.
  `check_all.py` checks that every stage names real phases, that no robot claims a phase that
  isn't for its kind, that every robot and simulated example has a stages file, that Handles
  things is each robot's last stage before Hand over, and that `README.md`'s robot table (generated from the stages files) is up
  to date.
- `Software/Mapping/stages.py` reads the RoboNova's stages from its folder through
  `Software/robots.py`, and an engine no longer holds one robot's stage list.
- `Development/Glossary.md` gains **phase**, **session** and **step**, and **stage** is reworded:
  "a step in one robot's life, numbered in its order, passing one or more phases". The camera
  page's **Stage** picker, which chooses a session, is renamed **Session**.
- A new robot (proposal 0002) writes its stages from the phases: which ones apply, in what
  order, and how it does each.
- To watch: a stage that passes several phases (the RoboNova's 9) can only be robot-tested as a
  whole. If one part is done and another isn't, split the stage, or let the phase show how many of its stages are robot-tested.
- 0025's status is "Accepted; amended by 0030".

**Since (2026-11-20, the maintainer's):** a fourth group, **Use it advanced**, between Use it and
Hand over, holds a new phase, **Advanced moves**, and Handles things, which stays every robot's
last stage before Hand over. Two more phases the same day: **Its language** in Get it working,
after Bring-up (a program in the robot's own language, downloaded and run), and **Feels its way**
in Use it, after Scripted (the RoboNova's touch stage stops being its own). Every robot now has a
stage for each phase that applies to it: the RoboNova's are 1-18 (2 roboBASIC, 9 touch, 14
Advanced moves, 15 Handles things, 16 the ESP32 head with 16L and 16low, 17 ROS 2, 18 Beyond), the
arms' 1-15 and the others' 1-17. Then, to line the robots up further: **Better power** after
Power (a monitor on the robot, a better pack where Power found a sag) and **Better body** after
Feels its way (the RoboNova's SwivelHips); Bring-up no longer asks for a wireless link or tilt
(Sees ahead does); Knows its heading and Knows where it is apply to arms too (the tool's); and the
RoboNova's two calibration stages are one. **A fix is a later stage that passes an earlier phase
again**, never a stage whose own test it can't pass: Power measures and finds a sag, Better power
(and the RoboNova's stage 11) fixes it. Then **Matches its simulation** at the end of Get it working (one script run
in the simulation and on the robot, compared, before anything scripted) and **Finds its limits**
before Advanced moves (its extremes found a step at a time: the spec its advanced moves work
within); Knows its heading now comes before Sees ahead. **Every robot has 21 stages, one per
phase, in the phases' order**, the RoboNova included: its LiFePO4 pack is part of Better power
(4) and SwivelHips is Better body (11), before its compass (12) and front sensor (13). A robot's
builds are the order its add-ons are refitted, which needn't be its stages' order (the RoboNova's
grip is its second build but stage 18). The phases themselves are in `Software/phases.json`.
