# Next steps

What's next for **the software** (the shared engines, the Control Room, the project), **in
order**. Only open work is listed: what's done is in `CHANGELOG.md` and each folder's README; why,
in `Development/Decisions/`. Each piece of work is a proposal in
[`Development/Proposals/`](Development/Proposals/README.md), which holds its steps, its status and
its discussion; this page only says the order.

**Each robot's next steps** (on the robot, or in its own files) are in its folder, in order; the
RoboNova's come first (`Mission/README.md`):

| Robot | What's next for it |
|---|---|
| The RoboNova | [`Humanoid/RoboNova1/Proposals/`](Humanoid/RoboNova1/Proposals/README.md): its moves, filming, the probe, calibrating, add-ons |
| The Moveo arm | [`Arm/Moveo/Proposals/`](Arm/Moveo/Proposals/README.md): onto the G-code driver, once 0025 is built |
| The Thor arm | [`Arm/Thor/Proposals/`](Arm/Thor/Proposals/README.md): onto the G-code driver, once 0025 is built |
| The Tamiya Baja King | [`Car/Tamiya-Baja-King/Proposals/`](Car/Tamiya-Baja-King/Proposals/README.md): build it and put it on the computer |

**Changing what's next:** write or edit the proposal, then put its line here (or in the robot's
list) where it belongs; take the line out when it's done. A small change needs no line here
([Decision 0053](Development/Decisions/0053-proposals-only-for-features.md)).

## Now: the real robot first (2026-12-02)

The maintainer, 2026-12-02: the software is well ahead of the robots, so the RoboNova's steps **on
the robot** come next, in its list's order ([`Humanoid/RoboNova1/Proposals/`](Humanoid/RoboNova1/Proposals/README.md),
"On the robot"). Shared work from the order below is done only when one of those steps needs it, or
while waiting on the robot; a new shared feature waits until the RoboNova has been through its
first stages on the robot.

**Generalise later** (the maintainer, 2026-12-02): what a real robot needs is built for that robot
first, in its folder; it moves into `Software/` when a second real robot needs the same thing, not
ahead of it.

## Built, to try on the robot

PC-tested only; each one's last step is the maintainer's, with the RoboNova:

- **First:** [0107](Development/Proposals/0107-get-it-working-over-the-link.md) Get it working over the link, part A:
  stage 2 by the probe (the stop, Find servos, the nudge, the sensors), with `Get-It-Working.bas` (the probe's program under its new name, with a slow nudge: to compile and download)
- [0055](Development/Proposals/0055-one-page-to-connect-probe-and-drive.md) Control, and
  0106 the stage in
  Control: *Try ALL OFF* and the five-minute link test, recorded
- [0054](Development/Proposals/0054-a-model-page-for-every-robot.md) The Model tab: its check on Real
- [0059](Development/Proposals/0059-measure-what-is-guessed.md) Measure what's guessed
- [0100](Development/Proposals/0100-a-gamepad-on-direct-control.md) A gamepad: the Picade's button names, the real pad
- [0049](Development/Proposals/0049-a-new-robot-drawn-from-its-kind.md) A robot drawn from its kind: step 0, and the
  probe reading the drawing (the RoboNova's drawing switches after stage 2 settles its elbows)
- [0080](Development/Proposals/0080-the-controller-and-how-it-talks.md) D6, ALL OFF's message (the stop)
- [0042](Development/Proposals/0042-probe-findings-and-accept.md) The probe's findings and Accept, after the probe's
  first real run (RoboNova [0008](Humanoid/RoboNova1/Proposals/0008-try-the-probe.md))

## Waiting on the maintainer's word

- **Press Start** whenever the Experiments tab's queue holds out-of-date results (queued 2026-12-02: the RoboNova's player data, out of date since `robots.py` changed)
- Discussing: [0101](Development/Proposals/0101-exploring-past-safety-zones-and-a-heading-to-map.md) exploring past safety zones,
  [0102](Development/Proposals/0102-a-robots-own-standing-pose.md) a robot's own standing pose,
  [0103](Development/Proposals/0103-importing-a-robots-makers-moves.md) importing a maker's moves,
  [0109](Development/Proposals/0109-the-link-from-stage-2-and-how-a-robot-is-driven.md) the link from stage 2, and how a robot is driven (it changes stage 2's list: answer before A5 if it's wanted first),
  [0114](Development/Proposals/0114-real-add-ons-from-ideal-ones.md) real add-ons made from ideal ones (it changes 0112's add-on page)
- [0119](Development/Proposals/0119-rules-in-config-not-code.md) rules in config, not code: part A (the kinds file) built; D1 (the controller files, one per board) waits on the maintainer's go-ahead, as it moves the probe's step limits; open questions 2, 4 and 5 before parts C, B and E (answer 2 with 0114's); part G (one joint model, Decision 0057): the car and quadcopter done, the arms after part D
- [0117](Development/Proposals/0117-what-each-stage-collects.md) step 3, the new checks that collect what nothing collects yet (servo setup, which moves a variant can run, battery at rest, the link's figures): until the moves are, stage 6 can't be robot-tested on a real robot
- The second RoboNova through stage 1 as Stock ([0115](Development/Proposals/0115-a-folder-for-every-variant.md), the maintainer's)
- [0053](Development/Proposals/0053-steps-a-cheaper-model-can-do.md) Steps a cheaper model can do: keep it or drop it
- [0078](Development/Proposals/0078-a-robot-is-its-moves.md)'s Hazard Log line (G1, ch 16) and 0080's F4 (the stop's reach)

## Shared work, in order

Done only when a step on a robot needs it, or while waiting on the robot. The phase numbers are
the order agreed 2026-11-28, which older notes cite.

### Get it working over the link (proposal 0107)

1. Part B: the power ramp lying down (stage 3) is built (B2), PC-tested: its steps agreed (2026-12-03); its Hazard Log lines are the maintainer's, then stage 3 on the robot; `Power-Test.bas` dropped for the variants that talk back (B2a)
2. Part C: the zero pose held and read back (stage 4) is built (C1), PC-tested: stage 4 on the robot, hanging free in its T pose (moved only while Move is held, each joint nudged, then its position checks), then the standing test, is the maintainer's (C2), with their Hazard Log lines, with its Hazard Log line; a camera to trim against and the joints' places from photos are [0108](Development/Proposals/0108-the-camera-at-zero-and-the-joints-measured-from-photos.md), Discussing

### Calibrate, after the link (proposal 0110)

1. [0110](Development/Proposals/0110-calibrate-after-the-link.md), accepted 2026-12-04: part A's panel (zeros still true, the joint map corrected from the position checks), after stage 4's first real run; part C's sensor panels; part B's stored moves are in `Get-It-Working.bas` and the Probe (4a), PC-tested: the program compiled and downloaded again is the maintainer's (4b), after settling how the zeros found at stage 4 reach the stored moves (its Discussion), with the first walk's Hazard Log line

### The live view from the drawing, and where an add-on sits (proposal 0111)

1. [0111](Development/Proposals/0111-the-live-view-from-the-drawing-and-where-an-add-on-sits.md): part A is built (the live view from the drawing, every kind); part B, an add-on's place in its fitting details with Off the robot the default, is Discussing (its questions 2 to 5 are the maintainer's)

### Programs (phase 6)

1. The RoboNova's programs on the shared routines: its templates rewritten
   ([0081](Humanoid/RoboNova1/Proposals/0081-the-robonovas-ports.md), 0080's E3), made for each variant's channels only
   ([0092](Humanoid/RoboNova1/Proposals/0092-only-the-channels-it-has.md), 0078's RoboNova part), its show-me probe
   ([0076](Humanoid/RoboNova1/Proposals/0076-show-me-probe.md)) and its power ramp
   ([0077](Humanoid/RoboNova1/Proposals/0077-power-ramp.md))
2. [0080](Development/Proposals/0080-the-controller-and-how-it-talks.md)'s group F: the tones recorded at the robot,
   listening for the beeps, reading the LCD (a text-reading library: a download, asked first)

### What builds on them (phase 7)

1. [0046](Development/Proposals/0046-a-simulation-for-every-stage.md) A simulation for every stage, with the player's
   export moved into `Software/` (Discussing)
2. [0088](Development/Proposals/0088-new-moves-designed-in-the-control-room.md) New moves designed in the Control Room (Discussing)
3. [0025](Development/Proposals/0025-arms-g-code-driver.md) The arms: a G-code driver and their moves (each arm's part:
   [0039](Arm/Moveo/Proposals/0039-moveo-on-the-g-code-driver.md), [0040](Arm/Thor/Proposals/0040-thor-on-the-g-code-driver.md))
4. [0027](Development/Proposals/0027-ble-or-wifi-link.md) A Bluetooth LE or Wi-Fi link in the Control Room

### Later (phase 8)

1. The ROS 2 hand-over: [0050](Development/Proposals/0050-ros2-hand-over-from-the-stages.md) built from what the stages
   recorded, [0056](Development/Proposals/0056-a-ros2-page-for-every-robot.md) a ROS 2 tab,
   [0051](Development/Proposals/0051-the-hard-parts-made-simple.md) the hard parts made simple (all Discussing), then
   [0032](Development/Proposals/0032-ros2-jazzy.md) ROS 2 Jazzy at stages 15 and 16
2. [0090](Development/Proposals/0090-rules-the-tools-enforce-and-more-agents.md)'s agents and skills (Discussing)

### The hosted copy does everything (proposal 0112)

1. [0112](Development/Proposals/0112-the-hosted-copy-does-everything.md), accepted 2026-12-07: A1 (the Add an add-on page, on the PC) is built; next A2 (the browser's copy of saved files, *Download all*), A3 (`serve.py`'s routes in the page), then A4 and A5; A6 (Real on the hosted copy, after a one-time tick) and its Hazard Log line are the maintainer's

### Alongside any of these

Accepted and standing on their own, done whenever there's room:
[0021](Development/Proposals/0021-comments-that-teach.md) comments that teach,
[0022](Development/Proposals/0022-macos-and-linux.md) macOS and Linux,
[0023](Development/Proposals/0023-self-collision-check.md) a self-collision check (the RoboNova's part: [0038](Humanoid/RoboNova1/Proposals/0038-robonova-self-collision.md)),
[0024](Development/Proposals/0024-urdf-joint-limits.md) the URDF's joint limits,
[0028](Development/Proposals/0028-send-any-move-live.md) send any library move live,
[0029](Development/Proposals/0029-offline-cache.md) the offline cache,
[0031](Development/Proposals/0031-mujoco-in-the-browser.md) physics in the browser,
[0034](Development/Proposals/0034-faster-path-search.md) a faster path search,
and [0035](Development/Proposals/0035-pytest-if-it-pays.md) pytest only if it pays.

## Parked (2026-12-02)

The simulations to help with building robots, 0062 to 0074 (servo heat, brown-out, sensor noise,
backlash, an arm's reach, missed steps, printed-part strength, falls, car handling, flying, hexapod
gaits, the link, controller timing): good ideas, not now. Each comes back when a step on a real
robot meets the problem it simulates. Their files were taken out on 2026-12-07 and are in git's history.
