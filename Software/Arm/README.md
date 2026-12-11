# Arm: move libraries for robot arms

**Status: PC-tested (2026-11-17). Nothing here has run on an arm:** neither the Moveo nor Thor
is built yet.

The shared engine for an arm's moves (layer 3 of [`../../Mission/Arms.md`](../../Mission/Arms.md)):
[`arm_moves.py`](arm_moves.py) checks each move against the arm's joint limits and turns it into
G-code for the arm's controller. Standard library only. It sends nothing: the G-code driver that
talks to the controller is still to come (`../../Development/Proposals/0025-arms-g-code-driver.md`).

```bash
.venv/Scripts/python.exe Software/Arm/arm_moves.py                          # check every arm's moves
.venv/Scripts/python.exe Software/Arm/arm_moves.py Arm/Thor --gcode wave    # one move's G-code
.venv/Scripts/python.exe Software/Arm/test_arm_moves.py                     # the tests
```

## Where an arm's moves live

Each arm keeps its own, reached through its `robot.json`:

| What | Where | Example |
|---|---|---|
| Joints' limits | its drawing, `body.json` `"limit_deg"` on each joint's part (named as the joint, with spaces; Decision 0057) | [`../../Arm/Thor/body.json`](../../Arm/Thor/body.json) |
| Joints' G-code letters and units per degree, in order; the gripper's command; feed rate and the G-code settings | `robot.json` `"controller"` `"gcode"` (its firmware's: Marlin's and GRBL's differ on one board) | [`../../Arm/Thor/robot.json`](../../Arm/Thor/robot.json) |
| How far inside its limits every move stays | `robot.json` `"arm"` `"margin_deg"` | |
| The moves | the file `"paths.arm_moves"` names | [`../../Arm/Thor/moves.json`](../../Arm/Thor/moves.json), [`../../Arm/Moveo/moves.json`](../../Arm/Moveo/moves.json) |

A new arm starts as a copy of the demo arm, [`../../Arm/Example-Arm/`](../../Arm/Example-Arm/README.md):
five joints and a gripper, with typical limits and G-code in degrees, so its G-code is made too.

A move is a list of **frames**. Each frame sets some joints, in degrees from the arm's zero
pose, and maybe the gripper (0 closed, 100 open); a joint it leaves out holds where it is.
`start` names the move it's meant to follow (`any`: from anywhere).

The basic moves, the same for every arm: `zero`, `ready`, `reach_forward`, `turn_left`,
`turn_right`, `wave`, `gripper_open`, `gripper_close`. The moves files are hand-written: edit
them, then run `arm_moves.py`.

## The checks

- every joint stays `margin_deg` (5) inside its limits; the gripper within 0-100
- only joints the arm has; no name twice; a status word from `../../Development/Testing.md`

The limits are the arms' published ranges (Thor: AngelLM's Asgard GUI; the Moveo: the
moveo_ros URDF), **not measured** on these arms, and which way "+" turns each joint is
unchecked. Reach and collision checks (`Arms.md`) need each arm's geometry and come later.

## G-code

One `G1` line per frame with the joints it sets, at `feed_deg_min` (kept slow for first runs),
then the gripper's command. **Thor:** the letters Asgard sends (art2's two motors on B and C,
in degrees), so its G-code is made. **The Moveo:** its axis letters and units aren't known yet
(BCN3D's Marlin has one E axis for two joints, and its units aren't degrees), so it says so and
makes none until `robot.json` `arm.gcode.ready` is set. Home the arm before any move.

**Only for the channels a variant has** (proposal 0078, Decision 0045): with `--variant` (or the
main one), a joint the variant hasn't got is never named and the gripper's command never sent
without the gripper (the example arm's is the grip add-on's), and a comment says what was left out.
Each joint's channel is its part in the arm's body drawing, named as the joint with spaces ("base
yaw"); an arm with no drawing yet (the Moveo, Thor) is sent every joint, and says so.

**Sending it** is the G-code dialect's (`../Links/dialects/gcode.py`, proposal 0041): a line at a time,
each after the arm's `ok`; an error, an alarm or silence stops the move, naming the line. This file
only makes the lines.
