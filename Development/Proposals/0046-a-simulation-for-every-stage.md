# 0046: A simulation for every stage

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-11-20 |
| **Robots** | The RoboNova first, then the example humanoid; every robot in time |
| **Area** | Simulation, mapping, the Control Room |
| **Issue** | (none yet) |

Goes with [0045](0045-robot-and-stage-first.md) (robot and stage first, then real or simulated):
with this, the Simulated side has something to show at every stage.

## The problem

Someone new should be able to see **what working looks like** at every stage before they try it
on their robot. Today the demo robot (the simulator's robot program over a simulated link,
`Software/Mapping/run_robot.py` `SimLink`) only covers mapping with a sonar or an IR sensor: stages
13, 14 and 15 and their variants. Touch (10) and the ESP32 head (19) are in the simulator but not
the demo robot; the other 16 stages have nothing in the Control Room's Simulated side, though some
have pieces elsewhere (the physics and the move player for Its moves, the builds for Better body).

## The idea

**Every stage gets a simulation of its test** (the test each stage has in `Software/stages.json`),
run on the Simulated side of 0045: pick the robot and the stage, switch to Simulated, and its tab
shows the stage being done. Where a live simulation isn't sensible yet, the stage shows a **filmed
clip** of it working, labelled as a film, never as a simulation, until one is.

They run **in the browser** wherever they can, so the hosted copy (no `serve.py`) shows them too;
one that needs the PC is marked, as Home marks such things now.

**The RoboNova first** (the mission), then the **example humanoid**; every other robot's stages say
"not simulated yet for this robot" until its turn, each robot's own as a proposal in its folder.

### Each stage's simulation (for the RoboNova; a draft to settle)

The starting point says what's there to build on; none of these is built as a stage's simulation yet.

| Stage | What its simulation shows | Starting point | Status |
|---|---|---|---|
| 1 Bring-up | The demo robot answers in Probe: every servo and sensor found and answering | Probe's demo robot (the stage passed to the probe) | not started |
| 2 Its language | A roboBASIC program checked, "downloaded" and run on the demo robot, the model moving line by line | the move converter, the Program tab's check | not started |
| 3 Power | What it draws as it holds and moves, and the voltage sag, from the servos' load in the physics and the pack's figures | the physics | not started |
| 4 Better power | The same with the LiFePO4 pack, the low-voltage warning firing before it's low | stage 3's | not started |
| 5 Zero | The model's joints going to zero, left against right | the URDF viewer | not started |
| 6 Calibrate | The model's moves against "measured" ones with a known error, then corrected | the URDF, the calibration programs | not started |
| 7 Its moves | Each library move run in the physics, its balance check shown | the physics and the move player | not started |
| 8 Matches its simulation | One script in the physics against a recorded run, the differences shown | the physics; a recorded run (a film until there is one) | not started |
| 9 Scripted | A fixed course walked in an arena, no sensing | the mapper's route mode (Decision 0013) | not started |
| 10 Feels its way | Mapping by touch | the simulator's touch stage; the demo robot needs touch | not started |
| 11 Better body | The same moves with and without SwivelHips, compared | the builds (`s5_power_yaw`) | not started |
| 12 Knows its heading | Turning to a heading and holding it, by the compass alone | a new simulator stage | not started |
| 13 Sees ahead, 14 Scans around, 15 Knows where it is | Mapping with that stage's sensors (and their variants) | the demo robot today | simulated (these run now) |
| 16 Finds its limits | The physics stepping up speed, turn and lean until it falls, the limits found written down | the physics | not started |
| 17 Advanced moves | Advanced moves in the physics, within stage 16's limits | the physics and the move player | not started |
| 18 Handles things | The grip picking up and placing something light | the grip's build in the physics | not started |
| 19 Thinks on board | Mapping with the ESP32 head's sensors | the simulator's stage 19; the demo robot needs ToF and LiDAR | not started |
| 20 ROS 2 | The simulated robot as ROS 2 nodes; in the browser, a film of it | [0032](0032-ros2-jazzy.md) | not started |
| 21 Beyond | (open: see below) | | not started |

Each row is built and checked on its own, in this order unless the maintainer reorders it: the
work is a checklist here, ticked as each lands.

## Why it's worth it

It makes every stage visible: someone can walk all 21 on the demo robot before owning the robot,
and someone with a robot sees what each stage's test should look like before trying it. It's
also the start of Matches its simulation (8) for every stage, not only for moves.

## What it would change

- **Shared or a robot's?** Each kind of simulation is a shared engine in `Software/` (the power
  model, the probe's demo answers, the program runner, the limits sweep), working for any robot
  with a `robot.json`; each robot's figures (its pack, its servos' load, its moves, its programs)
  stay in its folder, reached through its `robot.json`.
- The Control Room's tabs (Probe, Program, Move library, Direct control, Map) get their Simulated
  side for each stage; Home's "what working looks like" links to it.
- New simulator stages (12, and the demo robot's touch and ESP32 sensors) are new keys
  (Decision 0025: keys never change, new ones are added), with their results scheduled, never run
  directly (Decision 0019).
- Physics in the browser depends on [0031](0031-mujoco-in-the-browser.md); until then a stage that
  needs the physics shows its recorded run (the player) and is marked as needing the PC to run
  again.
- **The player's export into `Software/`** (handed over from [0091](0091-the-simulation-built-from-the-add-ons.md)'s
  step 5, the maintainer, 2026-11-29): the RoboNova's `Software/Simulation/player/export_sim.py`, which already
  runs its courses by variant, moved into `Software/` so any robot's stages can have a recorded run.
- **Decisions to read first:** 0015 (physics simulation), 0019 (experiments are scheduled), 0025
  (stages and simulator keys), 0032 (the shared stages).
- **Safety:** none on its own (nothing moves a real robot); stages 16 and 17 repeat hazard M3
  wherever they're shown.
- Films used as clips are the project's own (`Media/`); anything else is checked and recorded in
  `THIRD-PARTY.md`.

## How we'd know it works

- A test per simulation (each engine's own tests, and `check_all.py` running them): it runs for the
  RoboNova and gives the stage's expected result (the sag shown, the joints at zero, the limits
  found, the course walked).
- `test_home.mjs`: every stage has a simulation or a labelled film for the RoboNova; no film is
  called a simulation.
- Each stage's simulation is **simulated** in the project's words; none of this makes a stage
  robot-tested.

## Other ways

- **Simulate only the sensing stages** (today). Leaves most of the path blank for a newcomer.
- **Films for every stage instead of simulations.** Quicker, and the series makes them anyway, but
  a film can't be tried with your own robot's settings; films stay the stand-in until a stage's
  simulation is built.

## Open questions

- **Does a stage's simulation count as its "simulated" status** in a robot's stage notes? (Suggested:
  yes, once it runs that robot's own files; the status is still set in the ✎ dialog.)
- **Stage 21, Beyond:** no simulation (it's whatever comes next), or a gallery of what others have
  done?
- The order of the rows: by stage number, or the ones with the most to build on first (7, 9, 5, 11)?

## Discussion

- 2026-11-20, the maintainer: all stages should have a simulation, so someone can easily see what
  working looks like.
- 2026-11-20, the maintainer agreed: a live demo of each stage's test, a labelled film where a live
  one isn't sensible yet (ROS 2, Beyond); the RoboNova first, then the example humanoid, the others
  "not simulated yet for this robot"; in the browser where possible, the hosted copy included.
- 2026-11-21, the maintainer's rethink: [0047](0047-the-roost-and-a-page-per-robot.md) starts each
  stage's simulation from the Sim button on its step, and [0048](0048-variants-from-add-ons.md) would
  cut the stages to Get it working, Use it (dance, route, map, find), Use it advanced and ROS 2, with the sensor
  stages becoming variants; this table would shrink to match if both are accepted.
- 2026-11-28: [0091](0091-the-simulation-built-from-the-add-ons.md) (Discussing) would build each variant's
  simulation from its add-ons, in place of the simulator's keys; a stage's simulation here would then be
  of the variant as it is.
