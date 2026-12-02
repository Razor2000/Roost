# Next steps

What's next for **the software** (the shared engines, the Control Room, the project), **in
order**, most important first in each part. Each piece of work is a proposal in
[`Development/Proposals/`](Development/Proposals/README.md), which holds its steps, its status and
its discussion; this page only says the order. What's done is described in each folder's README;
why, in `Development/Decisions/`.

**Each robot's next steps** (on the robot, or in its own files) are in its folder, in order; the
RoboNova's come first (`Mission/README.md`):

| Robot | What's next for it |
|---|---|
| The RoboNova | [`Humanoid/RoboNova1/Proposals/`](Humanoid/RoboNova1/Proposals/README.md): its moves, filming, the probe, calibrating, add-ons |
| The Moveo arm | [`Arm/Moveo/Proposals/`](Arm/Moveo/Proposals/README.md): onto the G-code driver, once 0025 is built |
| The Thor arm | [`Arm/Thor/Proposals/`](Arm/Thor/Proposals/README.md): onto the G-code driver, once 0025 is built |
| The Tamiya Baja King | [`Car/Tamiya-Baja-King/Proposals/`](Car/Tamiya-Baja-King/Proposals/README.md): build it and put it on the computer |

**Changing what's next:** write or edit the proposal, then put its line here (or in the robot's
list) where it belongs. A small change needs no line here ([Decision 0053](Development/Decisions/0053-proposals-only-for-features.md)).

## Now: the real robot first (2026-12-02)

The maintainer, 2026-12-02: the software is well ahead of the robots, so the RoboNova's steps **on
the robot** come next, in its list's order ([`Humanoid/RoboNova1/Proposals/`](Humanoid/RoboNova1/Proposals/README.md),
"On the robot"). Shared work from the order below is done only when one of those steps needs it, or
while waiting on the robot; a new shared feature waits until the RoboNova has been through its
first stages on the robot.

## The order (2026-11-28)

The proposals for variants, add-ons, ports, programs and simulation touch each other, so they're done
in this order (agreed 2026-11-28). A proposal still **Discussing** is listed where it would go once
accepted: nothing in it is built before then. A step marked here *(phase N)* waits for that phase.

### 0. The structure, then the first commit

The maintainer (2026-12-01): what decides where files live, what's in git and the stage numbers
comes before the first commit, so history starts with the structure in place. No restore point
until then: back up the folder before each piece.

1. [0090](Development/Proposals/0090-rules-the-tools-enforce-and-more-agents.md) Rules the tools enforce: the hooks (Done 2026-12-01; the agents and skills left for later)
2. [0099](Development/Proposals/0099-tests-on-test-robots-checks-in-the-control-room.md) Tests on test robots only (one per kind, frozen), each robot's checks in the Control Room (Done 2026-12-01: the Checks tab; every test, Python and JavaScript, on the test robots), so the check passes however the robots stand
3. [0093](Development/Proposals/0093-handles-and-launches-as-optional-stages.md) Handles things and Launches things, and [0095](Development/Proposals/0095-talks-to-the-control-room.md) Talks to the Control Room, together: 18 stages, the numbers changed once (both Accepted 2026-12-01; Done 2026-12-02, PC-tested, the Hazard Log's lines with the maintainer's OK)
4. [0060](Development/Proposals/0060-programs-one-folder-deep.md) Programs one folder deep, `Programs/<variant>/`, every variant's in git; the rest of the robot's folder from a list the maintainer approves first (Accepted 2026-12-01; Done 2026-12-02, PC-tested, Decision 0051, accepted 2026-12-02; the RoboNova's simulation results queued again for Start)
5. 0080's programs (**The work**, group E): the `say_`, `hear_` and `read_` routines made for each variant, builds by variant (the RoboNova's own parts, 0076, 0077, 0081 and 0092, stay in phase 6) (E1, E2 and E4 to E7 done 2026-12-02, PC-tested; E3, the RoboNova's templates, is its 0081 in phase 6)
6. [0096](Development/Proposals/0096-native-programs-made-by-the-control-room.md) A variant's native programs made by the Control Room, every variant's kept in git, one Python maker, run in the page by Pyodide on the hosted copy (Accepted 2026-12-01; no JavaScript port: Decision 0052, 2026-12-02; Done 2026-12-02, PC-tested; group E's templates written straight into it)
7. Nothing shared that's the RoboNova's (the maintainer, 2026-12-02): [0104](Development/Proposals/0104-robobasic-a-shared-language.md) roboBASIC a shared language (Done 2026-12-02), the default robot in `roost.json`, each robot's generated files in its own `robot.json`, `check_all.py` over every robot with programs
8. [0003](Development/Proposals/0003-first-commit.md) The first commit (then press Start once: the queue holds every out-of-date result) (made and published 2026-12-01, then taken down: it comes after the rest of phase 0; Done 2026-12-02, with the structure in place)

### 1. Finish what's in progress

1. [0061](Development/Proposals/0061-get-it-working-step-by-step.md) Get it working, step by step: Switch on, Native program control, Power, Zero and Calibrate kept apart; each stage a to-do list and the Sim readiness it leaves (Done 2026-12-01; the RoboNova's show-me probe and power ramp are its 0076 and 0077, phase 6)
2. [0048](Development/Proposals/0048-variants-from-add-ons.md) Variants built from configurable add-ons, and the stages in four phases (everything built; only every result made again is left: the queue started 2026-12-01 is doing that)
3. [0086](Development/Proposals/0086-the-example-humanoids-on-the-physics-check.md) The example humanoids (16 and 18 servos) on the physics check: block URDFs, a very basic new move library, a shared balance check (Done 2026-12-01: the move check run on Start)

### 2. What a variant is

1. [0078](Development/Proposals/0078-a-robot-is-its-moves.md) A robot is its body and its moves: a body change makes a new robot, a variant only adds parts, every command only for the channels the variant has (Accepted 2026-11-28; 0087's channel check and 0091's move set rest on it)

### 3. The shared formats: ports, mounts, sensors

1. [0080](Development/Proposals/0080-the-controller-and-how-it-talks.md) with [0041](Development/Proposals/0041-links-as-plug-ins.md) and [0087](Development/Proposals/0087-what-a-variant-has-room-for.md), one piece of work (Accepted 2026-11-28; the steps are 0080's **The work**, groups A to C): the port format, mounts and pins, what a variant has room for; each robot's numbers; the engines' checks. **Pulled forward from [0091](Development/Proposals/0091-the-simulation-built-from-the-add-ons.md):** the shared sensor models (`Software/sensors.json`) and the add-ons' `simulate` format, since 0080's programs read the same file. The RoboNova's part is [0081](Humanoid/RoboNova1/Proposals/0081-the-robonovas-ports.md)

### 4. The simulation from the add-ons

1. [0091](Development/Proposals/0091-the-simulation-built-from-the-add-ons.md) The simulation built from each variant's add-ons, in place of the simulator's keys and the list of robot builds (Done 2026-11-29; its step 1 done with phase 3; the export's move into `Software/` handed to 0046)
2. [0049](Development/Proposals/0049-a-new-robot-drawn-from-its-kind.md) Add a robot by drawing it from its kind's demo robot: the body diagram, its one URDF (the block URDF the next step needs: done for every drawing, with meshes by channel and the match test, 2026-11-29; the RoboNova's switches after stage 2 settles its elbows), the Add a robot page (with [0002](Development/Proposals/0002-add-a-robot-step-by-step.md): built 2026-11-29 with its drawing editor, Mirror, a photo and a robot's own drawing changed; every variant's drawing and the side view built the same day; step 0 and the probe reading the drawing wait on the maintainer)
3. The other demo robots on the physics check, built the new way from the start: [0082](Development/Proposals/0082-the-example-spider-on-the-physics-check.md) the spider, [0083](Development/Proposals/0083-the-example-quadcopter-on-the-physics-check.md) the quadcopter, [0084](Development/Proposals/0084-the-example-car-on-the-physics-check.md) the car, [0085](Development/Proposals/0085-the-example-arm-on-the-physics-check.md) the arm (Accepted 2026-11-29; 0082 done the same day: the spider walks in the physics, its move check scheduled; 0083 done 2026-12-01: the micro quad flies in the physics, its move check scheduled; 0084 done 2026-12-01: the desktop car drives in the physics, its move check scheduled, arenas have drops; 0085 done 2026-12-01: the arm clamped to a desk, its moves and a pick and place, its move check scheduled)
4. [0089](Development/Proposals/0089-physics-before-the-arena.md) Physics before the arena (Accepted 2026-12-01, Decision 0047; its five steps under **The work**: steps 1 and 2 done the same day; Done 2026-12-01, every step; Start pressed the same day: every move check and arena table made again under the rule, all up to date; the rule kept for the RoboNova, whose get-ups fail in the physics; a spread never below the profile's). **Then press Start once:** 0091 and 0089 each make every saved result out of date, so they land back to back

### 5. The Control Room

1. [0075](Development/Proposals/0075-one-place-for-the-control-rooms-choices.md) One place for the Control Room's choices (a shared state module), before the pages below (Done 2026-12-01, Decision 0048: `js/state.js`)
2. 0087's variant dialog (the budget bar, the settings form) and 0080's *What it can do* card (0080's **The work**, group D) (D1 to D5 done 2026-12-01; D6, ALL OFF's message, is the maintainer's: the stop), with [0055](Development/Proposals/0055-one-page-to-connect-probe-and-drive.md) One page, Control, whose link column 0080 changes (built 2026-12-01, PC-tested; trying it with the RoboNova is the maintainer's)
3. [0054](Development/Proposals/0054-a-model-page-for-every-robot.md) The Model tab under every robot and its Sim readiness (what isn't simulated listed since 0091, 2026-11-29; the PC side is done 2026-12-01, the check on the RoboNova on Real is the maintainer's)
4. [0059](Development/Proposals/0059-measure-what-is-guessed.md) Measure what's guessed (built 2026-11-26; to try on the RoboNova)
5. [0100](Development/Proposals/0100-a-gamepad-on-direct-control.md) A gamepad on Direct control (the Picade Player X first), after 0055 so it goes into Control's work area (built 2026-12-01, PC-tested; the Picade's button names, the real pad and the robot are the maintainer's)
6. [0105](Development/Proposals/0105-the-probe-lists-the-variants-sensors.md) The probe lists the variant's sensors from its add-ons, each on its pin, and a sensor's port kept in one place (Done 2026-12-02, PC-tested: `wiring.json` made from the drawing, the examples' Stock without sensors, the hosted copy too)
7. [0106](Development/Proposals/0106-the-stage-in-control-the-stop-and-the-link-tested.md) The stage in Control: its to-do where the work is, the stop and the link tested and recorded, before stage 8 on the real robot (Accepted 2026-12-02; built the same day, PC-tested on Sim; trying it on the robot is the maintainer's)

### 6. Programs

1. The RoboNova's part of 0080's group E (the routines themselves moved to phase 0, with 0060 and 0096): its templates rewritten ([0081](Humanoid/RoboNova1/Proposals/0081-the-robonovas-ports.md)), its programs made for each variant's channels only ([0092](Humanoid/RoboNova1/Proposals/0092-only-the-channels-it-has.md), 0078's RoboNova part), its show-me probe as the probe's beeps build ([0076](Humanoid/RoboNova1/Proposals/0076-show-me-probe.md)) and its power ramp on the new routines ([0077](Humanoid/RoboNova1/Proposals/0077-power-ramp.md))
2. 0080's group F: the tones recorded at the robot, listening for the beeps, reading the LCD (a text-reading library: a download, asked first), the Hazard Log line for the stop

### 7. What builds on them

1. [0046](Development/Proposals/0046-a-simulation-for-every-stage.md) A simulation for every stage, of each variant as it is, with the player's export moved into `Software/` (from 0091) (Discussing)
2. Simulations to help with building robots, each its own proposal (Discussing): [0063](Development/Proposals/0063-brown-out-and-run-time.md) brown-out and run time (after 0087's supply), [0064](Development/Proposals/0064-sensor-noise-and-faults.md) sensor noise and faults (after `sensors.json`), [0073](Development/Proposals/0073-the-link-latency-drop-outs-range.md) the link in simulation (after 0041); and any time: [0062](Development/Proposals/0062-servo-load-and-heat.md) servo load and heat, [0065](Development/Proposals/0065-backlash-deadband-and-give.md) backlash, deadband and give, [0066](Development/Proposals/0066-arm-reach-and-payload.md) an arm's reach and payload, [0067](Development/Proposals/0067-stepper-missed-steps.md) stepper missed steps, [0068](Development/Proposals/0068-printed-part-strength.md) printed-part strength, [0069](Development/Proposals/0069-falls-and-impacts.md) falls and impacts, [0070](Development/Proposals/0070-car-handling.md) car handling, [0071](Development/Proposals/0071-flying-thrust-hover-and-wind.md) flying, [0072](Development/Proposals/0072-hexapod-gait-stability.md) hexapod gait stability, [0074](Development/Proposals/0074-timing-on-the-controller.md) timing on the controller
3. [0088](Development/Proposals/0088-new-moves-designed-in-the-control-room.md) New moves designed in the Control Room on 0086's engines (Discussing)
4. [0025](Development/Proposals/0025-arms-g-code-driver.md) The arms: a G-code driver and their moves, as a 0041 dialect (each arm's part: [0039](Arm/Moveo/Proposals/0039-moveo-on-the-g-code-driver.md), [0040](Arm/Thor/Proposals/0040-thor-on-the-g-code-driver.md))
5. [0027](Development/Proposals/0027-ble-or-wifi-link.md) A Bluetooth LE or Wi-Fi link in the Control Room, as 0041 transports
6. [0094](Humanoid/RoboNova1/Proposals/0094-the-basic-sensors-one-add-on-each.md) The RoboNova's basic sensors, one add-on each (Done 2026-12-01)

### 8. Later

1. The ROS 2 hand-over: [0050](Development/Proposals/0050-ros2-hand-over-from-the-stages.md) built from what the stages recorded, [0056](Development/Proposals/0056-a-ros2-page-for-every-robot.md) a ROS 2 tab, [0051](Development/Proposals/0051-the-hard-parts-made-simple.md) the hard parts made simple (Discussing), then [0032](Development/Proposals/0032-ros2-jazzy.md) ROS 2 Jazzy at stages 15 and 16
2. [0030](Development/Proposals/0030-publish-and-host.md) Publish on GitHub, and a hosted copy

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
[0035](Development/Proposals/0035-pytest-if-it-pays.md) pytest only if it pays,
[0053](Development/Proposals/0053-steps-a-cheaper-model-can-do.md) steps a cheaper model can do,
and [0042](Development/Proposals/0042-probe-findings-and-accept.md) the probe's findings and Accept (after the probe's first real run, RoboNova [0008](Humanoid/RoboNova1/Proposals/0008-try-the-probe.md)).
