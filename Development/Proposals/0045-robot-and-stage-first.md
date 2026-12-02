# 0045: Robot and stage first, then real or simulated

| | |
|---|---|
| **Status** | Declined: replaced by [0047](0047-the-roost-and-a-page-per-robot.md) (2026-11-21) |
| **Opened** | 2026-11-20 |
| **Robots** | Any |
| **Area** | Control Room: Home's guided start and the top bar |
| **Issue** | (none yet) |

Goes with [0046](0046-a-simulation-for-every-stage.md) (a simulation for every stage), which makes
every stage worth picking on the simulated side. Changes part 2 of [0037](0037-home-page.md) (the
guided start) and the top bar it sets.

## The problem

The software is there to help someone get a robot up and running, stage by stage; filming,
simulation and mapping are extras on top. But the Control Room asks the wrong things first. Home's
guided start opens with **"Do you have a robot here?"** (the link), and its stage question, like the
top bar's stage picker, is really **"what has the demo robot got fitted?"**: a simulator key
(Decision 0025) that only matters for mapping. So of the 21 stages only 13, 14 and 15 can be picked,
and the rest are shown off. A newcomer with a robot at Bring-up is asked about arenas and sensors
before anything that helps them bring it up.

## The idea

The guided start and the top bar ask, in this order:

1. **Which robot?** The real robots first, then the examples in their own group (as today,
   `js/choices.js`).
2. **Which stage?** All 21, in their four phases, each by its name, the one the robot is at now
   (its first not robot-tested, from its stage notes) picked for you and marked **now**. Every
   stage can be picked: the stage says what you're working on, and so what the software offers.
3. **Real or simulated?** A switch. **Real** is the serial link today (Bluetooth LE or Wi-Fi later,
   [0027](0027-ble-or-wifi-link.md)), with the safety note Home shows now. **Simulated** is the demo
   robot. **An example is always simulated:** the Real side is shown but off, saying the example
   has no robot to plug in. On Real, a stage past where the robot's notes say it is gets a warning
   (what isn't robot-tested yet), but is allowed: that's how the next stage starts. Stages 16 and
   17 on Real also show hazard M3 (on the mat, on the floor).
4. **What do you want to do?** Only what fits the stage and the switch (the draft table below),
   each opening its tab. Filming, Experiments and the Timeline are offered at every stage, last,
   as extras.

**Only what the task needs is asked.** The **arena** is asked only when the task maps or drives a
course (the Map tab, Scripted). The simulator's **variants** (13x, 14low, 15u, ...) are no longer
part of choosing a stage: they're a detail of the simulated robot, a small picker on the Map tab
(and beside the switch when Simulated), its first choice the stage itself.

**Picking a stage never changes the robot's stage notes.** Its status words (PC-tested, simulated,
robot-tested) are still edited in its ✎ dialog, so nothing is marked done by browsing.

**The top bar** shows the same in the same order: robot, stage, Real/Simulated; the arena only on
the tabs that use it. Home and the top bar stay one set of choices, each following the other (as
built today, `js/choices.js`).

### What each stage offers (a draft to settle)

| Stage | Tabs offered (besides Film, Experiments and the Timeline at every stage) |
|---|---|
| 1 Bring-up | Connection, Probe |
| 2 Its language | Program |
| 3 Power, 4 Better power | Probe (its readings), Direct control |
| 5 Zero, 6 Calibrate | Probe, Program (its calibration programs), Move library (the model) |
| 7 Its moves | Move library, Direct control |
| 8 Matches its simulation | Move library, Experiments |
| 9 Scripted | Program, Direct control, Map (its course) |
| 10 Feels its way to 15 Knows where it is | Map, Direct control |
| 11 Better body | Move library, Direct control |
| 16 Finds its limits, 17 Advanced moves | Move library, Direct control |
| 18 Handles things | Direct control, Move library |
| 19 Thinks on board | Map, Probe |
| 20 ROS 2 | (no tab yet: [0032](0032-ros2-jazzy.md)) |
| 21 Beyond | (none) |

Kept as data beside `home.json`'s steps (each step already names its phase), so a new tab or stage
changes a file, not code.

## Why it's worth it

It puts the mission first: a robot brought up stage by stage, the extras after. Every stage is
something to pick, real or simulated, so someone can see the whole path before owning the robot,
and someone with a robot starts where it actually is.

## What it would change

- **Shared or a robot's?** All shared (`Software/Control-Room/`): `home.js`, `index.html`'s top bar,
  `js/choices.js`, `home.json` (the stage-to-tabs table). Each robot's "now" comes from its stage
  notes, through its `robot.json`, as Home reads it today.
- **The stage picker's meaning changes:** its value becomes a shared stage's key (`bringup`,
  `scan`, ...), not a simulator key. Everything that reads it as a simulator key (the demo robot in
  `js/link.js` and `js/python.js`, Probe's demo stage in `js/tabs.js`, the map's session, "Watch a
  run here" in `js/editors.js`, the ✎ stages dialog's custom stage) reads the **variant** picker
  instead. The simulator keys stay inside the code and the saved results (Decision 0025 unchanged).
- **The link picker** becomes the Real/Simulated switch (Real still choosing serial, and later
  0027's links: 0041 would make them plug-ins).
- `Product/Features.md` (Home, the top bar), `Product/Site-Map.md` (the top bar's pickers), the
  Control Room README, and 0037's table of questions.
- **Decisions to read first:** 0007 (the Control Room), 0025 (stages and simulator keys), 0030 and
  0032 (the shared stages in phases).
- **Safety:** no new hardware. The Real side keeps Home's safety note and ALL OFF; a stage past the
  robot's notes warns; 16 and 17 show hazard M3.

## How we'd know it works

- `test_home.mjs`: every stage offers at least one tab that exists (or says none yet); an example
  is never Real; the stage picked for a robot is its "now"; the guide and the top bar give the same
  choices for every robot.
- `test_app.py` / the Control Room's tests: the demo robot, Probe and the map take the variant
  picker, and a saved result's simulator key is unchanged.
- PC-tested in the browser pane: the guided start through to each tab for the RoboNova at its
  stage, and for an example (Real off); the top bar and Home following each other.

## Other ways

- **Keep the link first** (today's order). It asks how to connect before what you're doing, and
  keeps the stage a simulator setting.
- **Keep the stage as the simulator's sensor fit, greyed where it can't simulate** (built
  2026-11-20). Honest, but most stages are off, and it doesn't help someone at Bring-up.
- **A separate "progress" picker beside the simulator's stage picker.** Two pickers both called a
  stage would confuse; the variant is the simulator's detail, so it gets the smaller place.

## Open questions

- The stage-to-tabs table above: is each row right, and should Film be offered at every stage or
  only at the filmed ones (`Mission/sessions.json`)?
- On the hosted copy, Real is off (no robot can be reached from a web page without the person's
  browser and cable): show it off with the reason, or leave it out?

## Discussion

- 2026-11-20, the maintainer: the software is to help someone get a robot up and running, with
  filming, simulation and mapping as optional extras; choose the robot and stage first, then a
  quick switch between real and simulated, and an example can never be real. Every stage should
  have a simulation, so someone can easily see what working looks like (0046).
- 2026-11-20, the maintainer agreed: picking a stage only chooses what's offered (the stage notes
  are edited in the ✎ dialog); a stage past the robot's notes on Real warns but is allowed; two
  proposals (this one, and 0046 for the simulations).
- 2026-11-21, the maintainer rethought it: [0047](0047-the-roost-and-a-page-per-robot.md) (the Roost
  and a page per robot) would replace this one, keeping its Sim/Real switch and "a demo robot is
  never Real", but with no robot or stage picker in the top bar; [0048](0048-variants-from-add-ons.md)
  cuts the stages down, so this one's stage-to-tabs table would become each stage's actions.
- 2026-11-21, the maintainer accepted 0047, which replaces this one: its Sim/Real switch and "a demo
  robot is never Real" carry over; the robot and stage pickers don't.
