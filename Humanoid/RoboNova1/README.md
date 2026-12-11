# RoboNova-1: from obstacle course to mapping

**New here?** This is one of [Roost](../../README.md)'s robots. [Open it on the hosted copy](https://razor2000.github.io/Roost/Software/Control-Room/#robot/Humanoid/RoboNova1) (nothing to install) to see its variants, stages and moves and drive its simulation; where it has got to is in the [robot table](../../README.md#the-robots); how robots, variants, add-ons and stages fit together, and how to work on it with the real robot, is in [the guide](../../Product/Guide.md).

**Series 1 of [Roost](../../README.md)** (Robots On One Software Tree), whose software is meant to control all of
these home robots. The RoboNova's part: **get this kind of robot (a Hitec MR-C3024 humanoid)
working in that software first.**

Can a 2005 **Hitec RoboNova-1** hobby humanoid, starting from the stock kit, **run an obstacle
course and then map a space it has never seen**? This folder takes one back to stock and
builds it up again, on film, one step at a time: first what the stock robot can do on its own,
then which add-ons help most and by how much, ending with a hand-over to ROS 2.

**This folder holds everything that's only the RoboNova's** (its profile, model, moves,
programs, add-ons, photos); the shared software it uses is [`../../Software/`](../../Software/).
`robot.json` tells the shared engines where each of its things is.

![Servo-level model of the robot](3D-Models/RoboNova-Block-Model/robonova_model.png)

**Start here: [`Humanoid/RoboNova1/Mission/`](Mission/)**. It covers the goal, the stages, the course, what the
stock robot can do, the add-ons ranked for the job, and how the mapping works.

## The stages at a glance

The 18 stages every robot goes through, in four phases ([`Software/stages.json`](../../Software/stages.json)), and how the RoboNova does each; new hardware makes a **variant** that goes through them again where it changes them (its variants and their notes: [`Variants/`](Variants/), a folder each; its add-ons, each a real part: [`Addons/`](Addons/README.md)). Each stage's test, and the variants, are in [`Mission/README.md`](Mission/README.md#the-stages).

| Phase | Stages |
|---|---|
| Get it working | 1 switch on, 2 native program control (roboBASIC), 3 power, 4 zero, 5 calibrate, 6 its moves, 7 matches its simulation, 8 talks to the Control Room |
| Use it | 9 dance, 10 route, 11 map (by touch on stock; by each variant's sensors), 12 find |
| Use it advanced | 13 finds its limits, 14 advanced moves, 15 handles things (the grips), 16 launches things (the dart launcher) |
| Hand over | 17 described in ROS 2 (its model and frames, generated), 18 runs in ROS 2 |

Its variants: stock; current (as it is now, 2026-11-29: a grip on each hand, the 2009 LCD (held off the robot) and four sensors, each its own add-on (tilt, LED pair, light, MaxSonar: proposal 0094), the IR receiver, the Bluetooth module); and gyros-head (current with two gyros, a compass, a turning head and the Bluetooth module). Two robots, each a **unit** (proposal [0118](Proposals/0118-two-robonovas.md)): current and gyros-head are RoboNova-1, the first (the maintainer's original); stock is RoboNova-1B, the second, built from spare parts, which goes through the stages as stock. Each variant's folder holds its own files: its drawing (`body.json`, if it has its own) and what was compiled for it and what's on the robot (`compiled.json`).

## Where to start

| You want to… | Go to |
|---|---|
| Understand the challenge and the plan | [`Humanoid/RoboNova1/Mission/`](Mission/) |
| Get an old RoboNova working (stage 1, Switch on) | [`Humanoid/RoboNova1/Proposals/`](Proposals/README.md) | **What's next for it, in order:** its planned work (on the robot, and its own files), one proposal each with its checklist |
| [`Humanoid/RoboNova1/Getting-Started.md`](Getting-Started.md) |
| Know what the stock robot can do, and measure it (stage 5, Calibrate) | [`Humanoid/RoboNova1/Mission/Stock-Robot.md`](Mission/Stock-Robot.md) |
| Build the course and the mapping arena | [`Humanoid/RoboNova1/Mission/Obstacle-Course.md`](Mission/Obstacle-Course.md) |
| Choose add-ons | [`Humanoid/RoboNova1/Mission/Addons.md`](Mission/Addons.md) (ranked), [`Humanoid/RoboNova1/Addons/`](Addons/) (details) |
| Practise the mapping in a simulator, and compare the stages |  [`Software/Mapping/`](../../Software/Mapping/) |
| See every move it knows, checked for tipping over | [`Humanoid/RoboNova1/Simulation/moves/`](Simulation/moves/) |
| Fix roboBASIC on Windows 10/11 | [`Humanoid/RoboNova1/Software/roboBasic/Windows-fix/`](Software/roboBasic/Windows-fix/) |
| Change the code: standards, testing, the checks | [`CONTRIBUTING.md`](../../CONTRIBUTING.md), [`Development/`](../../Development/README.md) |

## What's here

| Folder | Contents |
|---|---|
| [`Humanoid/RoboNova1/Mission/`](Mission/) | The plan: stages, course, stock capabilities, add-ons ranked, mapping |
| [`Humanoid/RoboNova1/Getting-Started.md`](Getting-Started.md) | Stage 1 (Switch on), and on into 2: inspect, charge, power up, connect, calibrate, reload |
| [`Humanoid/RoboNova1/Programs/`](Programs/README.md) | **What you download onto it**, one folder for each variant (`stock/`, `current/`, `gyros-head/`): the roboBASIC programs for its stages, made by `regenerate_all.py`, never edited by hand (proposal 0060) |
| [`Humanoid/RoboNova1/Software/`](Software/README.md) | **What makes its programs** (templates, move lists, `regenerate_all.py`, `make_probe.py`, the previous owner's programs, the roboBASIC Windows fix) and its own checks and tests |
| [`Humanoid/RoboNova1/Simulation/`](Simulation/moves/README.md) | **Its simulation**: the **move library** (every move checked for tipping over) and its roboBASIC tools, its URDF model, its physics results, the simulation player's export |
| [`robonova1.json`](robonova1.json), [`wiring.json`](wiring.json) | Its mapping profile, and each part's channel and AD port |
| [`robot.json`](robot.json) | Where the shared engines find each of its things, and its settings (standing pose, servos, physics) |
| [`firmware.json`](firmware.json) | Its controllers' firmware: what's on the robot (as recorded), the builds that exist, which add-ons need which. Shown on the Control Room's Program tab |
| [`../../Software/`](../../Software/) | The shared software it runs on: the mapper and simulator, the Control Room, the probe and camera pages, the physics and URDF engines |
| [`Humanoid/RoboNova1/Addons/`](Addons/) | 24 add-ons, each with a README: sensors, Bluetooth, battery upgrade, **ESP32 controller** (printed carrier), per-limb current sensing, **RoboNova Mk II** on smart servos with sensing feet |
| [`Humanoid/RoboNova1/3D-Models/`](3D-Models/) | OpenSCAD model of the robot, one joint per servo, with a measuring checklist |
| [`Humanoid/RoboNova1/3D-Models/Chair/`](3D-Models/Chair/) | A 3D-printable display throne for the robot |
| [`Humanoid/RoboNova1/Docs/`](Docs/) | Reference notes; what this particular robot came with |
| [`Humanoid/RoboNova1/Media/`](Media/) | The robot's photos, and notes on them (the course clips and videos: [`../../Media/`](../../Media/)) |
| [`Development/`](../../Development/README.md) | Coding standards, minimum testing, and `check_all.py` (every automatic check) |

### Its files, each with one job and one writer

[`robot.json`](robot.json) is the front door: the shared engines find each of the robot's files from
its `"paths"` (proposal 0001; every key's job: [`../../Software/robots.py`](../../Software/robots.py)).
**Typed** by hand, **saved** by the Control Room, or **generated** by a script (never edited by hand):

| `robot.json` path | File | Written by |
|---|---|---|
| `profile` | [`robonova1.json`](robonova1.json): what the mapper knows of it | typed, or saved (✎ Robot) |
| `wiring` | [`wiring.json`](wiring.json): each part's channel and AD port | made from its drawing by Software/body.py --wiring (✎ Robot and the probe save into the drawing) |
| `body` | [`body.json`](body.json): its body diagram (stock's; a variant with its own has it in its folder, current's is [`Variants/Current/body.json`](Variants/Current/body.json)): each part on the humanoid outline, its parent, axis (signed as its 3D model turns: `-roll`), range, length (from the manual's drawing, p.10, each marked `"documented"`), the hips' and shoulders' exact `offset_mm` on the body, and joint-map row. Within 0.5 mm of the 3D model, joint by joint, but the elbows turn differently (pitch in the drawing, roll in the model: to check at stage 2's sign-off), so its URDF still comes from the model (`test_block_urdf.py`) | typed (the Control Room will save it) |
| `joint_map` | [`joint_map.csv`](Simulation/moves/joint_map.csv): each channel's joint, offset and direction | typed (later from the probe's findings, proposal 0042) |
| `library` | [`moves.json`](Simulation/moves/library/moves.json): every move, checked | generated (`build_library.py`) |
| `urdf` | [`robonova.urdf`](Simulation/urdf/robonova.urdf) and its meshes | generated (`generate_urdf.py`) |
| `programs` | [`Programs/`](Programs/README.md): its programs, one folder for each variant | generated (`regenerate_all.py`) |
| `physics_results`, `player_data` | the physics results and the simulation player's data | generated (`matrix.py`, `export_sim.py`) |
| `sessions` | [`Mission/sessions.json`](Mission/sessions.json): its filming sessions | typed |
| `sessions_built` | [`Mission/sessions-built.json`](Mission/sessions-built.json): their timelines | generated (`make_sessions.py`) |
| `firmware` | [`firmware.json`](firmware.json): its controllers' firmware, as recorded | typed |

## This robot

The robot this project started from is the maintainer's own, with many add-ons
they fitted back in 2009 (its current variant) (the docs' "previous owner" is the maintainer then):
- a chest sonar, a tilt sensor, an LCD
- a Bluetooth module and gamepad
- a gripper
- a spring-loaded **dart launcher** carrying a Sharp IR sensor.

The docs are written for a **stock** robot, with notes where this one differs. For the
course, the dart launcher comes off. Background: [`Humanoid/RoboNova1/Docs/Previous-Owner-Robot.md`](Docs/Previous-Owner-Robot.md).

## Status

Documented as it goes. **Almost nothing has been run on the robot yet:** `Calibration.bas`
ran on it on 2026-11-12, and nothing has been measured from it. The step lengths, balance
checks and every simulated result come from models with assumed errors, so they're provisional
until the calibration is done; each document says what to measure. The story so far, robot and
software side by side: [`Development/Timeline/Timeline.md`](../../Development/Timeline/Timeline.md). Each README says what has been built, compiled or confirmed, and what is still a
design.

## Safety

- Power-up and upload with the robot lying on a towel and a hand near the switch. Old servos
  can snap into position.
- Course runs: a clear floor, nothing it can fall off, and someone ready to catch it. Falls
  are part of the game, but a fall off a table isn't.
- The dart launcher fires **rigid plastic darts** from a spring: never point it at a person or an
  animal, and wear eye protection when testing it. Treat it as loaded until you've checked. Take it off for course runs.
- LiFePO4 and LiPo packs need the right charger and care: see the battery add-on.
- Every known hazard and what prevents it: [`Development/Hazard-Log.md`](../../Development/Hazard-Log.md).

## Licence

- **Code** (roboBASIC, Python, Arduino/ESP32 sketches, OpenSCAD, batch files): **MIT**, see
  [`LICENSE`](../../LICENSE)
- **Documentation, STL models and images:** **CC BY 4.0**, see
  [`LICENSE-DOCS.md`](../../LICENSE-DOCS.md)
- **The maintainer's 2009 programs, built on Hitec's RoboNova template** (and Matt Bauer's
  demo routines), are included with credit; those parts remain their authors'. The move
  library is the project's own: its moves were rebuilt on the robot model in 2026
  (`Simulation/moves/design_moves.py`, Decision 0027).
- **Other people's material** (Hitec manuals and software, datasheets, firmware, community
  programs and models) is **not included**. [`THIRD-PARTY.md`](../../THIRD-PARTY.md) lists it, with
  links to public copies.

RoboNova, roboBASIC and Hitec are trademarks of their owners; this project isn't affiliated
with them.
