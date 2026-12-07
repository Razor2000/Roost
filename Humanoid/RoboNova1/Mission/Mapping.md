# How the robot maps a space

Mapping needs three things at once:
1. **where the robot is:** its position and, above all, which way it's facing
2. **what it can sense from there:** distances to walls and boxes
3. **somewhere to do the sums:** the MR-C3024 works in whole numbers, so a PC (or later an
   ESP32) keeps the map.

## The map

An **occupancy grid**: the floor divided into 5 cm squares, each marked unknown, free or
occupied. Every distance reading draws a line from the robot's sensor out to the reading:
- the squares along the line are **free**
- the square at the end is **occupied**.

Many readings average out the noise. The map ends up as a picture, with walls and boxes
dark, free floor light and unexplored areas grey.

## Where the robot is (pose)

| Source | How | Error |
|---|---|---|
| **Move odometry** (every variant) | Each library move shifts the robot by a measured amount: `forward_walk` ≈ 10 cm (model; measure in stage 5, Calibrate). The PC adds them up | Grows with every move. Distance error is small; **turn error is large** (no hip yaw: turns slip) |
| **Heading sensor** (gyros-head, and the variants made from it) | Compass or IMU reads the real heading after every move; it replaces the guessed turn angle | Compass: a few degrees, upset by steel and motors. IMU (BNO085): about 1-2° over a run |
| **Walls** (any variant that sees distance) | Two distance readings along a wall give the wall's angle; walls in a room are usually square, so heading can be corrected against them | Good indoors |
| **Scan matching** (the esp32-lidar variant) | Each 360° scan is fitted to the map so far | Good; the standard method |
| **Markers** (a later camera variant) | A camera sees a printed tag at a known place | Exact, when one is in view |
| **Closing the loop** | Returning to the door, a known place, shows the total error, which is spread back along the path | Improves the whole map at the end |

**Why heading matters most:** with a 5° heading error, after walking 1.5 m the robot thinks
it is 13 cm away from where it really is (1.5 m × sin 5°). Every wall it maps from there is
shifted. A distance error of 5 % only shifts it 7.5 cm, along the direction of travel.

## What it can sense, stage by stage

| Stage | Sensor | Readings per stop | Map quality to expect |
|---|---|---|---|
| 3 | **Touch** (arm servo pushed back) | 1, only on contact | A dotted outline of what it bumped into |
| 4 | Front sonar or IR | 1 straight ahead | Enough to avoid obstacles; a map only as good as the walking path |
| 6 | Sensor on a **head pan servo** | 5-9 (sweep −60° to +60°) | A rough room outline and the boxes: the first real map |
| 7 | **Multi-zone ToF** (8×8) on the head | 64 in a 63° cone | Much denser; still needs turning to see behind |
| 7 | **2D LiDAR** | Hundreds, all round | A proper map; scan matching fixes heading too |

**Sensor quirks:**
- **Sonar** (MaxSonar EZ1) has a wide beam. A reading means "something is somewhere in this
  cone", so the map marks an arc, not a point. It is good for not hitting things, blurry for
  maps.
- **IR and ToF** are narrow and give sharper walls, over a shorter range: IR 10-80 cm, ToF
  up to about 4 m.
- **Mounting height:** a sensor about 23-30 cm up sees walls and tall boxes, but **not low
  obstacles**. Keep arena obstacles at least 30 cm tall, or add a second sensor tilted
  down.

## How a run works (a turning-head variant such as gyros-head: stock controller + Bluetooth + pan servo)

The robot and the PC take turns. **The PC decides; the robot moves and reports:**

```
PC (mapper)                                  Robot (MR-C3024, roboBASIC)
  choose the next move from the map  ──ERX──►  run the library move (GOSUB mv_forward_walk)
                                                stop, sweep the head: 7 readings
  update pose and map  ◄──ETX── "M forward_walk" / "H 92" / "R -60 87" ... "R 60 41" / "D"
  ...repeat until the arena is explored, then send it back to the door
```

- **Commands in:** single code numbers on ERX at 4,800 baud, as the Bluetooth gamepad
  already sends (`Owner-Safe-Start.bas` handles codes 65-75). A mapping program adds a code
  per library move.
- **Reports out**, one line each:
  - `M <move>`: a move finished
  - `H <degrees>`: heading, if fitted
  - `R <pan°> <cm>`: one reading per pan angle
  - `T <tilt>`: tilt, to spot a fall
  - `D`: done, ready for the next command.

  4,800 baud carries about 480 characters a second: plenty.
- **Exploring:** the PC heads for the nearest **frontier**, the edge between free and
  unknown squares, until none are left inside the walls. A simpler fallback is the
  right-hand rule: keep a wall on the right.
- **Safety stays on the robot:** if the front sensor reads under about 15 cm, or the tilt
  sensor says it's falling, the robot stops or gets up by itself, whatever the PC sent.

**The ESP32 head** (a variant of its own) moves the PC's job onto an ESP32 on the robot. It talks to the MR-C3024 the same
way (codes in on ERX, lines out on ETX), adds the IMU and ToF or LiDAR, and sends the map to
a PC or phone over Wi-Fi to watch live.

## Open-source mapping software, and where it fits

The project's own `rnmap` (in `../../../Software/Mapping/`) is deliberately tiny:
- standard-library Python
- runs unchanged on a PC and in the Control Room (in the browser, via Pyodide)
- drives a stock controller over a 4,800-baud link.

The established projects below assume more: usually a LiDAR, wheel odometry, and Linux or
ROS 2. They become useful with the ESP32 head, when an ESP32 or a Raspberry Pi joins the robot.
Listed from memory (2026-11-12): check each project's current state before relying on it.

| Project | What it does | Where it fits |
|---|---|---|
| **slam_toolbox** (ROS 2) | 2D LiDAR SLAM: builds the map and corrects the position as it goes; the ROS 2 default | the ESP32 head, with a Pi companion and the LD06-class LiDAR |
| **Google Cartographer** (ROS / ROS 2) | 2D and 3D LiDAR SLAM | Same; a heavier alternative |
| **Nav2 + explore_lite** (ROS 2) | Path planning and frontier exploration: the same idea as `rnmap/explorer.py`, industrial strength | With slam_toolbox, on the Pi |
| **RTAB-Map** | Mapping from a camera, depth camera or LiDAR, with loop closure | A camera head, or an old phone as the head |
| **ORB-SLAM3** | Visual(-inertial) SLAM from an ordinary camera; research-grade | Camera stages; needs real computing power |
| **BreezySLAM** | A small LiDAR SLAM in Python and C; no ROS needed | Could slot into `rnmap` for the esp32-lidar variant, keeping the PC/phone set-up |
| **PythonRobotics** (Atsushi Sakai) | Clear, educational Python versions of occupancy grids, Kalman and particle filters, path planners | The best source for improving `rnmap`'s position estimate and explorer |
| GMapping, Hector SLAM | Older LiDAR mappers (ROS 1) | History; replaced by slam_toolbox |
| Webots, MuJoCo, Gazebo | Physics simulators that can host these | `../Simulation/` (the URDF model) |

**The path:**
- **The sensors, head and low-sensors variants** stay with `rnmap`. Nothing above runs on a roboBASIC robot over a slow
  serial link.
- **The esp32-lidar variant:** try BreezySLAM inside `rnmap` first (no new platform).
- **Stages 17 and 18 (ROS 2), with a Pi:** ROS 2 with slam_toolbox, Nav2 and explore_lite. The MR-C3024 or
  ESP32 stays the walking controller, driven by the same letter commands.

## Should the project use ROS 2 for everything?

**Not before the ESP32 head.** ROS 2 is the standard robot software platform, and from there it's
worth adding (stages 17 and 18, Hand over). But on the stock controller it doesn't fit this robot, and much of what the project
needs isn't in it. ROS 2 belongs alongside `rnmap`, not in place of it.

**What ROS 2 does better than this project's software:**

| Area | ROS 2 | This project |
|---|---|---|
| Mapping | slam_toolbox, Cartographer: they match each scan to the map, and correct earlier drift when the robot comes back to a place it knows (loop closure) | A plain grid; position from adding up moves, plus outside fixes |
| Navigation | Nav2: planners, recovery behaviours, costmaps; explore_lite for frontiers | A small frontier explorer |
| Arms | MoveIt: 3D collisions, solvers for 6+ joints, smooth paths | A plan (`Arms.md`) |
| Simulation | Gazebo: real physics, loading this project's URDF | A 2D arena and a static balance check |
| Viewing and replay | RViz (live 3D view), rosbag (record and replay a run) | PNG maps and text logs |
| Community | Thousands of packages and drivers | This project |

**What ROS 2 lacks for this robot:**
1. **A driver for the MR-C3024.** None exists; a bridge from this project's protocol would
   have to be written anyway.
2. **The way the robot moves.** Nav2 steers by sending a speed many times a second and
   expects wheel-style odometry just as often. The RoboNova performs fixed library moves of
   2-3 s each, landing somewhere roughly known. `rnmap`'s explorer is built around that:
   "which of these moves gets me closest?"
3. **Enough sensor data.** slam_toolbox matches scans of hundreds of points. The sensors and head variants give
   1-7 readings per move, so there's nothing to match until the LiDAR (the esp32-lidar variant).
4. **Checked, generated moves.** Nothing in ROS keeps a library of keyframe moves for a
   hobby humanoid, checks their balance, and writes roboBASIC that runs on the controller by
   itself (`Humanoid/RoboNova1/Simulation/moves/`).
5. **Learning an unknown robot quickly.** The probe page finds channels, limits and
   directions with live video. In ROS, each board needs its own hardware interface first.
6. **Running anywhere.** ROS 2 really wants Ubuntu Linux, several GB of install and some
   setup. `rnmap` is standard-library Python: this PC, a phone (the Android plan), a browser.
7. **Being readable.** The whole mapping stack is about 2,000 lines. ROS 2 is a course of its
   own.

**The plan:**
- **The variants on the stock controller:** this project's software, as now.
- **Now, on Wi-Fi, if wanted:** Gazebo can load `Humanoid/RoboNova1/Simulation/urdf/robonova.urdf`
  for a physics check of the walking moves, beyond the static balance check. It needs Linux
  (or WSL on Windows) and a large download.
- **The ESP32 head variants (ESP32 head with LiDAR and IMU, or a Pi companion):** a small **bridge** turns the
  robot's report lines into ROS messages. Then slam_toolbox, RViz and rosbag work on the real
  robot, and the two mappers can be compared on the same run:

  | Report line | ROS 2 message |
  |---|---|
  | `R` / `A` readings (a sweep) | `sensor_msgs/LaserScan` |
  | `M <move>` (nominal step from the profile) | `nav_msgs/Odometry` + the `odom → base_link` transform |
  | `H <deg>`, IMU | `sensor_msgs/Imu` |
  | `L` fix | `geometry_msgs/PoseWithCovarianceStamped` |
  | `B` bump, `F` fallen, `V` battery | `std_msgs` topics |

  The other way, a navigation goal becomes a chain of library moves, chosen by the same
  rule `rnmap`'s explorer uses. So the robot still only ever runs checked moves.
- **A later ESP32-controller variant:** micro-ROS on the ESP32 makes the robot a native ROS 2
  device.
- **Arms beyond the RoboNova's own:** MoveIt, via the URDF.

## Software (`../../../Software/Mapping/`)

**Built (2026-11-12):** steps 1 and 2 below, in simulation: the mapper, the explorer, an arena simulator and scoring, with every sensor fit compared over 10 runs (`../../../Software/Mapping/README.md`). The odometry lives in the robot's profile (`../robonova1.json`, in the RoboNova's folder) rather than the move library. Also built since: the robot's program and a live serial link (steps 4 and the link). Still to build: step 5 (ESP32), and stage 6's real measurements in place of the estimates.

1. **Mapper (PC, Python):**
   - reads the robot's lines (Bluetooth serial port, or a saved log)
   - keeps the pose and the grid, and draws the map
   - scores it against a truth drawing of the arena (`Obstacle-Course.md`).
2. **Arena simulator (PC, Python):** a 2D arena with walls and boxes, plus a simulated
   robot that moves by the library moves (with your measured odometry and its spread) and
   reads simulated sensors (a sonar cone, IR or ToF rays).
   - The mapper and the exploring strategy can be developed and scored here **before the
     robot walks a step**.
   - Stage 5's (Calibrate) measurements go straight into it.
3. **Odometry in the move library:** add each move's measured `dx`, `dy`, `turn` and their
   spread to `../Simulation/moves/library/moves.json`, so the mapper, the
   simulator and the robot all use the same numbers.
4. **roboBASIC mapping program:**
   - a small program (only the library moves it needs) that takes move codes on ERX
   - after each move, sweeps the head and sends the report lines
   - keeps the fall and too-close safety rules.
5. **The ESP32 head's firmware:** the mapper and the exploring code from steps 1-2, moved on
   board, with the IMU and ToF or LiDAR.
