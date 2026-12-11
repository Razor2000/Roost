# The RoboNova's proposals

The planned work for the RoboNova: tasks on it and changes to its own files
(`Humanoid/RoboNova1/`). **The order of this list is the order they're done in:** this page is the
RoboNova's part of what's next, as [`NEXT-STEPS.md`](../../../NEXT-STEPS.md) is the shared
software's. Work on the shared engines or the Control Room is a proposal in
[`Development/Proposals/`](../../../Development/Proposals/README.md), which also has the rules (how
a proposal goes, the template, and the numbers, which every proposals folder shares).

**The order with the software's** (2026-11-28, `NEXT-STEPS.md`): 0081 waits for the shared programs work (0080), so
it comes after the filming and fitting work that doesn't need it. 0076 and 0077 are parked (2026-12-11, proposal 0109:
a link from stage 2).

**Changing what's next for the RoboNova:** write or edit the proposal, then put its row here where
it belongs.

**Finished and parked proposals are taken out** (2026-12-07, proposal 0113: 0094 done, 0036 parked): what they
built is in the changelog and this robot's README, and the files are in git's history.

## On the robot

| # | Proposal | Where | Status |
|---|---|---|---|
| [0004](0004-first-moves-on-the-robot.md) | The library's moves on the robot, and why it fell | On the robot | Accepted |
| [0008](0008-try-the-probe.md) | Try the probe on the robot | On the robot | Accepted |
| [0005](0005-pre-map-stages-filmed.md) | The pre-map stages, filmed | On the robot | Accepted |
| [0006](0006-strip-back-to-stock.md) | Part A: strip back to stock | On the robot | Accepted |
| [0007](0007-compile-the-rest.md) | Compile the rest of the programs | On the robot | Accepted |
| [0009](0009-first-mapping-run.md) | The Control Room and the first mapping run with the real robot | On the robot | Accepted |
| [0010](0010-calibration.md) | Run and film the calibration | On the robot | Accepted |
| [0011](0011-overview-video-real-clips.md) | The overview video's real clips | On the robot | Accepted |
| [0012](0012-measure-the-table-top.md) | Measure the table top | On the robot | Accepted |
| [0013](0013-measure-a-dart.md) | Measure a real dart and the barrel | On the robot | Accepted |
| [0014](0014-voltmeter-pod.md) | The voltmeter pod | On the robot | Accepted |
| [0015](0015-lcd-backpack.md) | The LCD backpack | On the robot | Accepted |
| [0016](0016-lifepo4-pack.md) | The LiFePO4 pack | On the robot | Accepted |
| [0017](0017-low-sensors.md) | Low sensors (the low-sensors variant) | On the robot | Accepted |
| [0018](0018-compass-stage-10.md) | A compass, for Map and Find (on gyros-head) | On the robot | Accepted |
| [0019](0019-course-1-route-mode.md) | Course 1 in route mode on the real robot | On the robot | Accepted |
| [0020](0020-record-robobasic-download.md) | Record roboBASIC's download | On the robot | Accepted |
| [0076](0076-show-me-probe.md) | The show-me probe: stage 2 for Stock, which doesn't talk back (each joint beeps its channel, then moves; filmed and ticked) (made as the probe's beeps build in the software's phase 6, 0080) | On the PC, then the robot | Parked (2026-12-11, proposal 0109) |
| [0077](0077-power-ramp.md) | The power ramp: stage 3, a little more load each step up to the most it can draw (on 0080's new routines, phase 6) | On the PC, then the robot | Parked (2026-12-11, proposal 0109) |
| [0081](0081-the-robonovas-ports.md) | Its ports (beeps, LCD, IR remote, ERX/ETX, the programming jack) written down, and each program made for the variant's (the shared side is 0080) (with 0080's phases 3 and 6) | On the PC, then the robot | Accepted; its ports done (0080's B2, 2026-11-28) |
| [0092](0092-only-the-channels-it-has.md) | It drives only the channels it has: its moves cut to each variant's channels, its programs switching on one channel at a time, a check on both; the SwivelHips RoboNova as a robot made from it (the shared side is 0078; with 0080's programs, phase 6) | On the PC, then the robot | Discussing |
| [0097](0097-the-bluetooth-connect-message.md) | The Bluetooth module's `CONNECT` / `DISCONNECT` lines read by its programs: never taken as commands, a beep and hello line confirming the link at start-up, a stop and stand when it drops | On the PC, then the robot | Discussing |
| [0116](0116-checks-in-get-it-working.md) | The short checks (zero point, speed test, simple calibration) inside `Get-It-Working.bas`, started from the Probe's row of checks; their standalone programs for Stock only (the battery check waits for 0107's power ramp) | On the PC, then the robot | In progress: built 2026-12-10, PC-tested; the compile and the robot run are the maintainer's |
| [0057](0057-shoulder-pods.md) | Shoulder pods: printed homes beside the head for the gyros and the Bluetooth module | On the robot | Discussing |
| [0058](0058-compass-mount.md) | A compass mount, away from the servos: on top of the head, or a mast behind it | On the robot | In progress |

## On the PC

| # | Proposal | Where | Status |
|---|---|---|---|
| [0118](0118-two-robonovas.md) | Two RoboNovas in one folder: Current and gyros-head are RoboNova-1, Stock is RoboNova-1B (the second, from spare parts); Stock's history moved onto Current; Current's drawing and compile record in its folder (its part of 0115) | On the PC, then the robot | Accepted (the maintainer, 2026-12-11, with 0115); built 2026-12-11, PC-tested; the second RoboNova through stage 1 as Stock is the maintainer's |
| [0098](0098-why-its-get-ups-fail.md) | Why its get-ups fail in the physics (the front one leans on the dart launcher; the back roll stops on its head) and how to fix them, so it can have arena runs (Decision 0047) | On the PC | In progress |
| [0038](0038-robonova-self-collision.md) | The RoboNova's self-collisions, and its servos' idle current | On the PC | Accepted |
| [0033](0033-reference-map.md) | A reference map | On the PC and the course | Accepted |
