# 0032: ROS 2 Jazzy at stages 15 and 16

| | |
|---|---|
| **Status** | Accepted |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "Next: on the PC") |
| **Robots** | Any (a shared bridge); first the RoboNova1, at its stages 15 and 16 |
| **Where** | On the PC |
| **Area** | Stages; mapping (`../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (`README.md`, "How a proposal goes").

## The work

- [ ] **ROS 2 Jazzy** (the long-term release, to 2029) as the stage 15 target in
  `Humanoid/RoboNova1/Mission/Mapping.md`: a bridge from the report lines to ROS messages
  (slam_toolbox, RViz, rosbag). Optional now, on Wi-Fi: Gazebo with the URDF (Linux or WSL).

### What stage 15 makes (its outputs, for each robot)

Stage 15's test is "It runs as a ROS 2 robot". These are what a robot has when it passes. The
engines are shared (`Software/`). Each robot's own files are in its folder and found through its
`robot.json`.

- [ ] **Its URDF, ready for ROS:** the generated model, plus the frames ROS needs: `base_link`,
  each sensor's frame (`laser`, `imu`, camera), mesh paths ROS can find, and joint limits from
  stage 12 (Finds its limits).
- [ ] **A description package:** the URDF and meshes as a ROS 2 package, so that
  `robot_state_publisher` and RViz can load it.
- [ ] **The bridge node** (shared): a serial or Wi-Fi link to the robot, which turns its report
  lines into topics (the table in `Mapping.md`) and commands back into library moves.
- [ ] **A topic map**, written down once: standard names and types (`/scan`, `/imu`, `/odom`,
  `/joint_states`, `/battery_state` as `sensor_msgs/BatteryState`, bump and fall), each with the
  report line it comes from.
- [ ] **Its TF tree:** `map → odom → base_link → sensor frames`. The bridge publishes
  `odom → base_link` from each move. `robot_state_publisher` adds the rest, from `/joint_states`
  (the servo positions).
- [ ] **Its moves as ROS calls:** an action to play a library move (with progress, cancellable),
  and services to zero, stop and read the battery. A navigation goal becomes a chain of checked
  moves, so the robot still only runs checked moves.
- [ ] **A stop that works through ROS:** an e-stop service, and the bridge stops the robot if it
  hears nothing for a set time (`Development/Hazard-Log.md`).
- [ ] **Launch files and parameters (YAML):** one to bring up the robot (bridge,
  `robot_state_publisher`) and one per use (mapping, navigation).
- [ ] **An RViz layout:** model, scan, map and path.
- [ ] **Its use configs:** slam_toolbox and Nav2 (with explore_lite) for robots that move about;
  MoveIt for arms.
- [ ] **Simulation (optional):** a Gazebo world and the URDF's sensor plugins, so that the same
  launch files run in simulation.
- [ ] **Tests:** the bridge's parsing, PC-tested without ROS installed (`Development/Testing.md`),
  plus a launch test under ROS.
- [ ] **Evidence:** a rosbag of a mapping run in an arena, and the film.
- [ ] **How to run it:** setup (Ubuntu 24.04 or WSL2, `ros-jazzy-desktop`, `colcon build`) and
  the commands, in the robot's README.

## Discussion

- 2026-11-19: moved from `NEXT-STEPS.md` as it was written there.
- 2026-11-19: kept in the shared list when the robots' proposals moved to their folders: the work is
  a shared engine, which the RoboNova is only the first to use.
- 2026-11-21: the stage number corrected to 15 (`Software/stages.json`). The maintainer asked for
  what ROS 2 needs besides the URDF, as stage 15's outputs; they're listed above.
- 2026-11-24: where each output comes from (generated from earlier stages' records, or the
  person's), a ROS 2 page, and splitting the stage in two, proposed in
  [0050](0050-ros2-hand-over-from-the-stages.md).
- 2026-11-24, the maintainer: the stage split in two (Decision 0037): 15 **Described in ROS 2**
  (the URDF, frames, description package, launch files and RViz layout below), 16 **Runs in ROS 2**
  (the bridge, moves as actions, the stop, slam_toolbox or MoveIt, the rosbag). "Stage 15" above
  means both, as written before the split.
