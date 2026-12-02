# 0050: The ROS 2 hand-over, built from what the stages collected

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-11-24 |
| **Robots** | Any (shared); first the RoboNova1 at stage 15 |
| **Area** | Stages (`../../Software/stages.json`), the project page's ROS 2 steps, a ROS 2 page in the Control Room |
| **Issue** | (none yet) |

How [0032](0032-ros2-jazzy.md)'s list of what stage 15 makes gets made: which parts come out of
the earlier stages by themselves, which the person must build, and the page that helps with
those.

## The problem

Stage 15 (ROS 2, the Hand over phase) has one test, "It runs as a ROS 2 robot", and its step on
the project page says *No page yet*. 0032 lists its outputs (a URDF with frames, a description
package, the bridge, a topic map, a TF tree, moves as actions, a stop, launch files, an RViz
layout, slam_toolbox, Nav2 or MoveIt configs, tests, a rosbag). Most of the facts behind them are
measured earlier (limits at stage 12, odometry at stage 5, power at stage 3), but nothing collects
them for ROS, so at stage 15 the person starts again, by hand, in ROS's own formats. And it's the
only stage that needs another computer (Ubuntu or WSL2), so it's where people will give up.

## The idea

Three parts: each earlier stage **records what ROS will need** as it's passed; the software
**generates** everything that follows from those records; a **ROS 2 page** shows what's ready,
what's missing and why, and helps with what only the person can do.

### What comes from where

| 0032's output | Made from | Stage that gives it | Who makes it |
|---|---|---|---|
| URDF, ready for ROS | The model (or 0049's block URDF), `base_link`, sensor frames | 1 Bring-up (body diagram, 0049), 5 Calibrate | **Generated** |
| Joint limits, velocities, efforts | Measured ranges and top speeds | 12 Finds its limits (else the servo's datasheet, marked) | **Generated** |
| Sensor frames (`laser`, `imu`, `sonar_front`) | Where each sensor sits and points | 1 Bring-up (the drawing's arrows), 5 Calibrate (measured) | **Generated**; the person checks them in the 3D view |
| Masses, inertias | Weighed parts | 3 Power (the pack), 5 Calibrate (weighed) | **Generated** |
| Description package | The URDF and meshes | All of the above | **Generated** |
| Topic map | Its report lines, its add-ons | 2 Its language, the variant's add-ons (0048) | **Generated** for add-ons the project knows; the person names the rest |
| `/joint_states` | Servo positions, zero offsets | 4 Zero | **Generated** (the bridge) |
| `/odom`, odom → base_link | Each move's step and turn, and how much they vary | 5 Calibrate, 7 Matches its simulation | **Generated**, with covariances from the measured spread |
| `/battery_state` | Volts, cells, warn and stop levels | 3 Power | **Generated** |
| Moves as actions and services | The move library, checked | 6 Its moves, 13 Advanced moves | **Generated** |
| The stop (e-stop, watchdog) | How long a move takes, the stop command | 6 Its moves | **Generated**; the timeout is the person's to confirm |
| Footprint, speeds for Nav2 | Size, measured speed and turn | 1, 5, 12 | **Generated**, as a starting tune |
| slam_toolbox and Nav2 settings | Sensor range and rate, footprint | The variant's add-ons, 10 Map | **Generated** as a starting point; **tuned by the person** |
| MoveIt (arms) | URDF, planning group, end effector | 1, 12 | **Partly**: the SRDF's groups from the drawing; the person checks them in MoveIt's Setup Assistant |
| Launch files, parameters | All of the above | | **Generated** |
| RViz layout | Model, scan, map, path | | **Generated** |
| Gazebo world (optional) | An arena (`Software/Mapping/arenas/`) as an SDF world | Any arena | **Generated** |
| A ROS driver for a sensor the project doesn't know | The sensor's own package | | **The person** |
| The ROS computer (Ubuntu 24.04 or WSL2, Jazzy, networking) | | | **The person**, with the page's steps |
| The tuning on the robot, the rosbag, the film | | 15 ROS 2 | **The person** |

So nearly everything is generated, **if the earlier stages recorded it**. What's left to the
person is the ROS computer, drivers for sensors the project doesn't know, tuning (SLAM, Nav2,
MoveIt), and the run itself.

### Steps added to earlier stages (not new stages)

Rather than a stage for collecting ROS facts, each stage that measures one gets one more line in
its notes: what it **records for ROS**, written through 0042's **Accept** (measured values with
their source, never typed). Where a stage has no measurement yet, the ROS page says which stage to
go back to.

| Stage | Records |
|---|---|
| 1 Bring-up | The body diagram (0049): parts, tree, axes; each sensor's spot and direction |
| 3 Power | The pack: cells, chemistry, warn and stop volts, what it draws |
| 4 Zero | Each joint's zero offset |
| 5 Calibrate | Step length and turn per move, and their spread (for the covariances); sensor positions measured |
| 7 Matches its simulation | How far the simulation is off (a check on the odometry) |
| 12 Finds its limits | Each joint's real range and speed; top speed and sharpest turn |

### Hand over in two stages (done, 2026-11-24: Decision 0037)

The one ROS 2 stage is split in two, so the half that's all generated can be passed on the PC, on
day one of ROS, without the robot:

| Stage | Test | Needs the robot? |
|---|---|---|
| 15 **Described in ROS 2** | Its model loads in RViz with every frame, the joints move from `/joint_states` played back from a recorded run, and the launch test passes | No: generated, on the ROS computer |
| 16 **Runs in ROS 2** | It's driven through ROS: a move played as an action, stopped by the e-stop, and a map made with slam_toolbox (or a pick with MoveIt, for an arm), with a rosbag and the film | Yes |

### The ROS 2 page

Opened from the ROS 2 steps on the project page (in place of *No page yet*), for one variant:

```
ROS 2 — RoboNova1, gyros-head
 Ready ●  Needs you ◐  Missing ○ (go back to a stage)

 ● URDF and frames      from Bring-up 2026-11-25, Calibrate —      [3D view]
 ○ Joint limits         Finds its limits not done: datasheet ranges used  [go to stage 12]
 ● Battery state        Power 2026-11-23
 ◐ Topic map            2 report lines with no topic: "G" "H"           [name them]
 ◐ E-stop timeout       2.4 s (slowest move x 2): confirm               [OK]
 ◐ Nav2 tune            starting values from Calibrate                  [edit]
 ● Launch, RViz, Gazebo world (Arena E)

 [Download the workspace (.zip)]   [How to set up the ROS computer]
```

- **Each output, with where it came from** (the stage and its date) or what's missing and which
  stage to go back to.
- **A 3D view of the frames** (the Simulation page's viewer, with the TF axes drawn), where the
  person checks each sensor points the right way and drags it if not, through Accept.
- **The topic map as a table:** each report line, its topic and message type; the ones the project
  knows are filled in, the rest have a picker of standard messages.
- **Nav2 and SLAM settings** shown as a short form of the settings that matter (footprint, speeds,
  inflation, scan range), with the generated value and why; the full YAML is in the download.
- **Download the workspace:** a zip of a colcon workspace (the description package, the bridge,
  launch files, configs), made by a script that also runs on its own (`Software/ROS2/`), so the
  ROS computer can make it too, from a clone of the repository.
- **How to set up the ROS computer:** Ubuntu 24.04 or WSL2 on Windows, `ros-jazzy-desktop`,
  `colcon build`, the commands to run, with buttons to copy each; a check that says which step
  failed from what the person pastes back (`ros2 doctor`).

### How much is collected, typed, or harder: an estimate

The same four tiers as [0049](0049-a-new-robot-drawn-from-its-kind.md):

- **Collected:** generated from the earlier stages' records.
- **Easy to enter:** a confirm, a pick, a drag.
- **Guided:** the person does it on a small page, a step at a time
  ([0051](0051-the-hard-parts-made-simple.md)).
- **Still hard:** what no page removes.

An AI agent can fill in any guided page as a draft (0051); it's a shortcut, never needed.

| Output (0032) | Tier | The page |
|---|---|---|
| URDF, frames, limits, masses, description package | Collected (if stages 1, 3, 5 and 12 recorded them) | |
| `/joint_states`, `/odom`, `/battery_state`, moves as actions, the stop | Collected | |
| Launch files, RViz layout, Gazebo world | Collected | |
| Sensor frames checked in the 3D view | Easy (drag through Accept) | |
| E-stop timeout, Nav2 footprint and speeds | Easy (confirm the generated values) | |
| The ROS computer (WSL2 or Ubuntu, Jazzy, networking) | Guided | **Set-up checklist:** a copy button per command, paste back what came out, each step turns green or says what usually went wrong |
| A sensor the project doesn't know | Guided (most); still hard (a sensor on the ROS computer with no ROS package) | **Reading to topic:** pick its report line, the standard message, units and frame; no driver needed for a reading the robot already reports |
| slam_toolbox and Nav2 tuning | Guided (hours in the arena) | **Tune and compare:** the settings that matter as sliders with what too high and too low look like, runs compared side by side |
| MoveIt (arms): planning groups, collisions | Guided | **Arm set-up:** tick the arm's joints, click the gripper, ignore neighbours' collisions |
| The run, the rosbag, the film (stage 16) | The person's, on the robot | |

**Roughly:** for a robot whose earlier stages recorded everything, about **70%** of the outputs
are collected, **15%** easy to enter, **13%** guided, and **2%** still hard. If the earlier stages
weren't recorded, the collected share falls to about 40%, and the rest is typed or measured again.
That's why the records come first.

By the hours, the guided part is most of the work: setting up the ROS computer and tuning
slam_toolbox and Nav2 take days, while generating the rest takes minutes. **Stage 15 (Described in
ROS 2) is almost all collected; stage 16 (Runs in ROS 2) is where the guided work is.**

## Why it's worth it

It turns the last stage from a separate project into a short step, which is what the mission's
"hand-over to ROS 2" means (`../../Mission/README.md`): the robot leaves Roost described, measured
and drivable in the ROS world. Splitting it in two lets every robot, even one not built yet (a
demo robot), pass the first half, and shows a ROS user what they'd get. Each stage's records also
make the earlier stages more worth filming: the numbers measured there are visibly used.

## What it would change

- **Shared or a robot's?** Shared: `Software/ROS2/` (the generator, the bridge node of 0032, the
  zip), the ROS 2 page, the records' format. A robot's: its records (in its variant's stage notes or
  a `ros.json` named in `robot.json`), and anything it adds by hand (a driver for its own sensor),
  in its folder.
- `Software/stages.json`: stage 15 split into 15 (`ros2model`) and 16 (`ros2`, the key kept so the
  robots' ROS 2 notes stay on the half that needs the robot), with their tests and actions; the
  Glossary, the stage counts and the tests changed; Decision 0037. **Done, 2026-11-24.**
- Records for ROS added to the notes of stages 1, 3, 4, 5, 7 and 12, written by 0042's Accept.
- 0032's work list stays as the list of outputs; this proposal says where each comes from, and adds
  the page. New page: `../../Product/Site-Map.md`.
- **Safety:** ROS can send commands from another computer. The bridge only plays checked moves
  (0032), the watchdog stops the robot if it hears nothing, and the e-stop works from the Control
  Room as well as ROS. A line in `../Hazard-Log.md` for a robot driven from a second computer.
- ROS 2, Nav2, slam_toolbox and MoveIt are Apache 2.0 or BSD; the generated packages use them, not
  copy them. Recorded in `../../THIRD-PARTY.md` when the bridge is built.

## How we'd know it works

- PC-tested, without ROS: the generator makes the workspace for each demo robot and the RoboNova;
  the URDF parses, every sensor in the topic map has a frame, every joint a limit and its source;
  a missing record shows as missing, not as a made-up value.
- Under ROS (the ROS computer): the launch test brings up `robot_state_publisher` and the bridge
  with a recorded run; RViz loads the layout. That's stage 15 passed, for a demo robot, simulated.
- Robot-tested: the RoboNova maps an arena through slam_toolbox at stage 16, with the rosbag and
  the film.

## Other ways

- **Only 0032's list, done by hand per robot:** works once, for the RoboNova, by someone who knows
  ROS; not for "any robot".
- **A new stage to collect the facts** ("Ready for ROS") before Hand over: simpler to explain, but
  it repeats measurements the earlier stages already make, and they'd drift apart.
- **Generate everything, including the tuning:** Nav2 and SLAM need tuning on the real robot in
  its real arena; generated values are a start, not a finish, and the page says so.
- **Run ROS inside the Control Room's PC directly (Windows):** Jazzy's Windows support is weak;
  WSL2 or a Pi on the robot is the usual way.

## Open questions

- Where do the ROS records live: in each variant's stage notes, or one `ros.json` per variant?
- The ROS computer: WSL2 on this PC, a Pi on the robot (Mapping.md's stage 15 with a Pi), or both
  written up?
- Which arm gets MoveIt first (the Thor or the Moveo), and does that wait for 0025?

## Discussion

- 2026-11-24, the maintainer: asked for the last step, full details for ROS 2: what can be built
  from what earlier steps collected (and whether to add steps to help), and what the person must
  build, with what page to help.
- 2026-11-24, Claude: written as above; 0049's body diagram is where the frames start.
- 2026-11-24, the maintainer: split the ROS 2 stage in two. Done: 15 Described in ROS 2, 16 Runs
  in ROS 2 (Decision 0037); the rest of the proposal is still Discussing.
- 2026-11-24, the maintainer: asked for estimates of how much is collected or easily entered, against
  what needs more from the person or an AI agent plugin. Added above, as estimates.
- 2026-11-24, the maintainer: the AI agent's tier gets a proposal of its own, shared with
  0049: [0051](0051-the-hard-parts-made-simple.md).
- 2026-11-24, the maintainer: asked for a ROS 2 page in the robot menu listing every file needed, how
  many exist and their status: [0056](0056-a-ros2-page-for-every-robot.md), which would make the
  ROS 2 page above a tab, file by file (still Discussing, like this one).
