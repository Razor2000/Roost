# Simulation

**Shared engines** (2026-11-15): [`physics/`](physics/README.md) (MuJoCo), [`urdf/`](urdf/README.md)
(the URDF generators, from a 3D model or a body drawing, and the model viewer),
[`moves/`](moves/README.md) (the shared balance check and the basic move designer, proposal 0086) and
[`player/`](player/README.md) (the simulation player) work for any robot with a `robot.json` (`../robots.py`). **Each robot's data and its own
tools** are in its folder: the RoboNova's move library, URDF, physics results and player data are
in `../../Humanoid/RoboNova1/Simulation/`. What follows was written for the RoboNova.

**Status:** the URDF ([`urdf/`](urdf/), 2026-11-11) is loaded in the physics simulation
([`physics/`](physics/README.md), 2026-11-14). Move converter and static tip-over check working ([`moves/`](../../Humanoid/RoboNova1/Simulation/moves/)): every
routine in `Owner-Safe-Start.bas` checked, results in [`moves/report.md`](../../Humanoid/RoboNova1/Simulation/moves/report.md),
and any routine can be played back in OpenSCAD. **Move library** built
([`moves/library/`](../../Humanoid/RoboNova1/Simulation/moves/library/)): the moves that programs are meant to use exclusively (rebuilt as the project's own, 2026-11-19, Decision 0027),
generated as roboBASIC subroutines (`Humanoid/RoboNova1/Software/roboBasic/MoveLibrary.bas`). Written 2026-11-10, options added 2026-11-11.

**Videos (2026-11-14):** [`player/`](player/) records the balance check move by move, and the
virtual robot mapping the course, as MP4s in `Media/Video/Simulation/`.

A simulated RoboNova lets you try moves, new walks and code changes **on screen before risking
the real robot**. Later it's also where a learned walking controller would be trained (see
the Mk II notes).

## The options at a glance

| Option | Physics? | Effort | Best for |
|---|---|---|---|
| **1. SimROBOT0 for ROBONOVA-1** (Hitec, 2008) | No (centre of gravity and collisions only) | **Low:** install and go | Designing and checking moves now; sending them to the robot |
| **2. The project's OpenSCAD model**, animated (**working**: [`moves/`](../../Humanoid/RoboNova1/Simulation/moves/)) | No, but a static balance check of every pose | Done | Seeing a `.bas` move frame by frame; finding moves that tip; checking limbs against the dart launcher |
| **3. Webots** | **Yes** | Medium: needs a robot model | Learning: friendly GUI, seeing the robot step and fall |
| **4. MuJoCo** | **Yes**, the best for walking | Medium to high | Balance, foot sensors, learned walking (Mk II) |
| 5. PyBullet, CoppeliaSim Edu, Gazebo, Isaac Sim | Yes | Medium to very high | See the table below |

**Suggested path:**
1. **Now:** install **SimROBOT** and try it.
2. **When you want physics:** use the **URDF model** in [`urdf/`](urdf/) (the shared
   groundwork, built from the OpenSCAD model), with **Webots** to learn and **MuJoCo** for
   the Mk II's balance and learned walking.

## 1. SimROBOT0 for ROBONOVA-1 (already here)

**Where:** `..\..\Install\Software\SimROBOT0\` (installer, manuals). It's Hitec-era software,
so it isn't in the public repository. Read from its 41-page operation manual:

- **3D RoboNova model** you pose by dragging limbs, with:
  - mirror and symmetry modes
  - flipping left and right
  - **"foot land"**, which puts a foot flat on the ground
  - a **centre-of-gravity display** to check balance
- **Motion editing:** keyframes on a timeline, playback, and **collision detection**. The
  readme warns that some of the sample motions collide.
- **Files:** saves and loads its own motions, and **imports RSF files** (roboScript's motion
  format from the CD). It does **not** read roboBASIC `.bas` programs.
- **Talking to the robot** (serial cable):
  - read the controller information
  - download the template
  - **send motions to the robot** and play them there
  - keep simulator and robot in sync
  - **capture poses from the robot**
- **Extras:** load a video next to the model to copy real movements; an "Assistant" with Lua
  scripting and speech.

**Limits:**
- **No physics:** it shows the centre of gravity, but won't simulate the robot falling.
- **Old software:** it's from 2008 and may need Windows compatibility settings on
  Windows 11.
- **It replaces the robot's program:** sending its template or motions to the robot
  overwrites what's there, like uploading from roboBASIC. Keep `Owner-Safe-Start.bas` ready
  to upload again.
- **Firmware:** check that pose capture works with your firmware 2.7.

## 2. The project's OpenSCAD model, animated

`..\..\3D-Models\RoboNova-Block-Model\RoboNova.scad` has every joint's position, axis and
channel number, plus the grip and dart launcher, and takes one angle per channel
(`robonova_ch()`). The converter in [`moves/`](../../Humanoid/RoboNova1/Simulation/moves/) turns the `MOVE` lines of any
`.bas` program into joint angles, checks every pose for tipping over, and writes playback
files for OpenSCAD's animation (`$t`). No physics, but it's a quick way to see a move,
check the arms against the dart launcher, and find the risky routines.

## 3–5. Physics simulators (all free)

| Simulator | Link | Good for | Effort |
|---|---|---|---|
| **Webots** | [cyberbotics.com](https://cyberbotics.com/) | **Learning.** Open source, runs on Windows, proper GUI, realistic physics, controllers in Python or C. Ready-made small humanoids (Robotis OP2/OP3, NAO) to learn from. | Medium |
| **MuJoCo** | [mujoco.org](https://mujoco.org/) | **Walking and balance.** Fast, accurate contact physics; the standard for humanoid research; suits the Mk II's foot sensors and **training a learned walking controller**. | Medium to high (less GUI) |
| PyBullet | [pybullet.org](https://pybullet.org/) | Quick Python experiments with a URDF model | Medium; little ongoing development |
| CoppeliaSim Edu | [coppeliarobotics.com](https://www.coppeliarobotics.com/) | GUI simulator, free for education, scripted in Lua or Python | Medium |
| Gazebo | [gazebosim.org](https://gazebosim.org/) | When the robot moves to ROS 2 | High; best on Linux |
| NVIDIA Isaac Sim / Isaac Lab | [Isaac Lab](https://isaac-sim.github.io/IsaacLab/) | Large-scale learned controllers | Very high; needs a powerful NVIDIA GPU |

### The shared groundwork: one robot model (URDF)

Every physics simulator needs a model of the robot. A **URDF** works in Webots, MuJoCo,
PyBullet and Gazebo, so it only has to be built once:

```
RoboNova.scad ──export each link──► STL meshes ─┐
joint positions, axes, limits ──────────────────┼──► URDF ──► Webots / MuJoCo / PyBullet / Gazebo
masses (weighed) ───────────────────────────────┘
.bas MOVE / SPEED / DELAY ──converter──► joint targets over time ──► replay in the simulator
```

- **Links:** one per body part: feet, shins, thighs, pelvis, torso, arms, head, dart launcher.
- **Joints:** the 16 servos, plus the grip and dart launcher aim. They use the HSR-8498HB's limits
  (manual p.11: 180° maximum, 10 kg·cm stall at 6 V, 0.20 s per 60°) as
  position-controlled actuators.
- **Done so far (2026-11-11):** the model has one joint per channel, exports each link on
  its own and prints a joint table, and `urdf\generate_urdf.py` turns those into
  `urdf\robonova.urdf` (estimated masses until the robot is weighed).
- **Masses:** weigh the robot, the battery and the dart launcher. Servos are about 55 g each.
- **Moves:** the converter uses the same scale as the servo decoding notes: roboBASIC 100 =
  1500 µs = centre, 1 unit ≈ 1° (`..\Servo-Position-Decoding\`).

## What simulation is good for

1. **Checking a move before running it:** does `forward_tumbling` land safely with the dart launcher's
   extra weight? Does the robot tip during `fast_walk`?
2. **Designing new moves and walks** (SwivelHips turning, sonar-walk turns) without wearing
   the real servos.
3. **Sizing the power:** joint torques show the peak current a move needs, to compare with
   the watt meter.
4. **Mk II and ESP32 work:** test the walking engine and foot-sensor balance, and later train
   a learned walking controller in simulation, then copy it to the robot.

## Next steps

1. **Install SimROBOT** (`..\..\Install\Software\SimROBOT0\SimROBOT0\Installer\`), then:
   - try posing, the centre-of-gravity display and the sample motions
   - test pose capture with the robot, and note whether it works with firmware 2.7
   - see whether the CD's RSF motion files import
2. **Weigh the robot**, the battery and the dart launcher.
3. **Measure the robot** (`..\..\3D-Models\RoboNova-Block-Model\MEASURING.md`), then
   rebuild the URDF (`urdf\generate_urdf.py --total-mass <grams>`) and load it in Webots
   or MuJoCo.
4. **Check the joint mapping on the robot** (two poses, see `moves\README.md`), and watch
   the four routines `moves\report.md` flags (`wing_move`, `arch_stretch`, `bendover`,
   `right_turn`) closely the first time.
5. **Replay the moves with physics** in MuJoCo or Webots (from `moves\out\moves.json`).
