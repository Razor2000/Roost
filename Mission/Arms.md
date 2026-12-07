# Arms: the same software for robot arms (design note)

**Status: a plan, 2026-11-13. Nothing here is built yet.** It sets out how the project's
software could drive a robot arm as well as a walking or driving robot, and a first test
using the RoboNova's own arm.

**Series 2 of the mission** (`README.md`): after the RoboNova's own arm, the same steps on
**the two robot arms the maintainer has**: the BCN3D Moveo ([`../Arm/Moveo/`](../Arm/Moveo/README.md),
5 axes, Arduino Mega + RAMPS, Marlin) and the Thor ([`../Arm/Thor/`](../Arm/Thor/README.md), 6 axes,
a GRBL fork). Both drive stepper motors, not servos: the shared software needs a stepper (or
G-code) driver beside the RoboNova's servo one.

## Why

The tools built for the mission already work for any servo robot as far as their *body*
goes:
- the robot probe finds channels and limits with live video
- the move library keeps every move as checked, named keyframes
- robot profiles and the URDF describe the robot.

What's RoboNova-specific is the *task*: walking somewhere and mapping it. An arm stays put;
its moves change where its **hand** is, not where the robot is. So an arm needs its own task
layer and its own safety check, but can share everything below them.

## The layers

| Layer | Same for every robot? | Walking or driving robot | Arm | Status |
|---|---|---|---|---|
| 1. Controller drivers | Yes | RoboNova `Get-It-Working.bas`, SSC-32, Maestro | the same | **Done** (`Software/Control-Room/Robot-Probe/`) |
| 2. Body description: channels → joints, limits, geometry | Yes | `joint_map.csv`, URDF, robot profile | the same | Done for the RoboNova; the profile needs a general `joints` section |
| 3. Moves: named keyframes + a safety check | The format, yes; the check, no | balance (will it tip over?) | reach, collisions, load | Library done; balance check done; the Moveo's and Thor's basic moves with a joint-limit check (`../Software/Arm/`, 2026-11-17); **reach, collision and load checks to write** |
| 4. Tasks | No: one module per kind of robot | explore and map (`rnmap`) | touch a point, pick and place, map the workspace | Mobile done; **arm not started** |

The rule stays the same for both: **a program moves the robot only through checked library
moves.** For an arm, a "move" may also be computed (go to this point); it's checked the same
way before it's sent.

## What an arm needs that we don't have yet

1. **Forward kinematics: joint angles → hand position.** Read straight from the URDF (each
   joint's offset and axis). This one is easy, and the rest depends on it.
2. **Inverse kinematics: hand position → joint angles.** For 3-4 joints, a few lines of
   trigonometry or a small numerical search; no library needed.
3. **Arm safety checks**, in place of the balance check:
   - **limits:** every joint within the probe's safe min/max
   - **reach:** the point is inside the workspace, not at full stretch
   - **collisions:** the hand and forearm stay clear of the body and the table (the table top arena, `Software/Mapping/arenas/table_top.json`, gives its size and the arm's base; simple boxes
     are enough)
   - **load:** with a grip load, the servo torque at the shoulder stays well under its rating.
4. **Paths:** move in small steps between checked poses, so nothing hits anything halfway.
   A straight line in joint space, checked at every step, as the balance check already does.
5. **Tasks:**
   - **touch a point:** the first test
   - **pick and place:** the gripper's open and close become moves like any other
   - **map the workspace:** below.

## Mapping with an arm: the easy version of the mission

An arm with a distance sensor on its wrist can map what's in front of it with the **same
mapper** (`rnmap`). The difference is where the sensor's position comes from:

| | Walking robot | Arm |
|---|---|---|
| Sensor position | guessed by adding up moves (drifts) | **worked out from the joint angles** (exact, to the servos' accuracy) |
| Biggest error | heading drift from slipping turns | servo backlash and the joint map |
| Map | floor plan (2D) | a slice of the workspace, or 3D with a pan |

So an arm can test the mapper and sensor models without the heading problem that limits the
walking robot (`../Software/Mapping/README.md`).

## First test: the RoboNova's own arm

The RoboNova already has two small arms. The left one, with the Hitec grip, is a 4-servo
arm. From the model (`../Humanoid/RoboNova1/3D-Models/RoboNova-Block-Model/RoboNova.scad`) and the URDF:

| Joint | Channel | Moves | Size |
|---|---|---|---|
| Shoulder pitch | 6 | swings the arm forward and back | axis 72 mm out from the centre line |
| Shoulder roll | 7 | raises the arm sideways | 7 mm below the pitch axis |
| Elbow | 8 | bends the forearm **sideways, in towards the body** (not forward) | 46.5 mm from the roll axis |
| Grip | 9 | opens and closes the thumb | fingertip about 100 mm from the elbow (estimate from photos) |

So the hand reaches about 15 cm from the shoulder. The sideways elbow limits where it can
point, which makes it a good small test of the inverse kinematics.

**Steps:**
1. **Probe the arm** (`../Software/Control-Room/Robot-Probe/`): safe min/max for channels 6-9, which way
   "+" goes, and snapshots. Robot standing in the standard pose, or held.
2. **Check the joint map** for 6-9 against the probe's snapshots (`joint_map.csv`: the grip
   entry is still a guess).
3. **Write forward kinematics** from the URDF, and check it against a photo: at a known pose,
   measure where the fingertip really is.
4. **Write the inverse kinematics and the arm checks**, and test them on the PC.
5. **"Touch this point":** a target in front of the robot (a coin on a box); the PC works
   out the pose, checks it, adds it to the library as a move, and generates the program.
   Film it.
6. **Then:** pick up something light (a ball of paper), and a wrist sensor for the
   workspace map (the Sharp IR from the dart launcher would do).

The robot stays standing throughout, so the balance check still applies: an arm stretched
forward moves the centre of mass. Both checks run on every arm move.

## Other arms

The same layers fit a hobby arm kit (for example a 4-6 servo arm on an SSC-32 or Maestro
board):
- the probe already drives those boards
- its profile gives the joints and their limits
- its geometry comes from a URDF (many kits publish one, or measure it as the RoboNova was)
- the arm checks and tasks are the same code.

A profile would gain `"kind": "arm"`, a `joints` list (channel, URDF joint, limits from the
probe), and the hand's tool (gripper channel, open and closed values).

## What we won't build

Full arm planning, with 3D collision meshes, 6-joint solvers and smooth trajectories, is what
**MoveIt** (on ROS 2) does. Rebuilding it isn't worthwhile. This project's place is small
servo robots, standard Python, no install, runnable on a phone, with every move checked. For
anything bigger, the URDF is the bridge: the same file loads into ROS 2 and MoveIt.

## Open questions

- **The servos' torque with the arm stretched out.** The HSR-8498HB is rated at about
  7 kg·cm (Hitec's figure at 6 V). At 15 cm that's a few hundred grams at the hand, less the
  arm's own weight. Worth measuring before the load check trusts a number.
- **Accuracy.** Servo backlash and the joint map's offsets decide how close "touch this
  point" can get. The calibration film (`Calibration.md`) and the probe snapshots will tell.
- **Should the arm checks live with the balance check** (`Humanoid/RoboNova1/Simulation/moves/`) or in
  a new `Software/Arm/` folder? Probably the checks with the balance check (they use the same
  model), and the tasks in a new folder, like `Mapping/`.
