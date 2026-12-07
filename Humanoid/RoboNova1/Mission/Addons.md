# Add-ons for the mission, ranked

Every add-on in `../Addons/`, judged on one question: **how much does it help the robot get
through an obstacle course and map an unknown space?** Each add-on, fitted, makes a **variant**
of the robot (proposal 0048: its real parts are in `../Addons/*/addon.json`, its variants in
`../variants.json`), which goes through the stages again where the add-on changes them. The
groups below are steps up, each one a variant the simulator can run; the robot itself has three
variants: stock, current and gyros-head (`README.md`, "Its variants"), and the *This robot* column says
which has each part. Costs are rough bands (2026, UK):
£ under £15, ££ £15-50, £££ over £50. Weights matter: everything on the head raises the
centre of mass. A variant's weight comes from its add-ons' `addon.json`, and the move check (the
Experiments tab) runs every move on it.

## What mapping needs, and what supplies it

| Need | Without it | Supplied by |
|---|---|---|
| **Heading** (which way it faces) | Every turn adds several degrees of error; the map smears | Compass, IMU (best), hip yaw (makes turns repeatable) |
| **Distance to things** | Can only map by touch | Sonar, IR, ToF, LiDAR |
| **Many directions per stop** | One reading per stop: slow and gappy | A pan servo under the sensor, a multi-zone ToF, or a LiDAR |
| **A computer that can do maths** | The MR-C3024 has whole numbers only | A PC over Bluetooth (Current and gyros-head), or an ESP32 on the robot (the ESP32 head) |
| **Knowing it fell** | A fall ends the run unnoticed | Tilt sensor or accelerometer (or an IMU) |
| **Steady power** | Step length and turn angle change as the battery drops | LiFePO4 pack (flat voltage curve) |

## The ranking

### Seeing ahead (the stock controller and roboBASIC; on Current)

| Rank | Add-on | Gives the mission | Cost | This robot | Folder |
|---|---|---|---|---|---|
| 1 | **Front distance sensor:** MaxSonar EZ1 (sonar), or Sharp IR (GP2Y0A21: 10-80 cm; GP2Y0A02: 20-150 cm) | Stops before obstacles; the sonar walk already works. Sonar has a wide beam (good for not hitting things, poor for maps); IR is narrow (better for maps, shorter range) | ££ / £ | The sonar on the chest (AD3) on Current; the Sharp, off with the dart launcher, rides the turning head on gyros-head | `Sonar-MaxSonar-EZ1`, `IR-Distance-Sensor` |
| 2 | **Tilt sensor** or 2-axis accelerometer | Knows it has fallen, which way, and runs the right get-up | £-££ | Yes (AD0 on Current, AD5 on gyros-head) | `Tilt-Sensor`, `Accelerometer` |
| 3 | **LCD** | Shows sensor readings and the step count on the robot: invaluable for tuning | £ | Yes, held off the robot (Current) | `LCD-Display` |

### Power and turning (still the stock controller; in no variant yet)

Not sensors: these make the robot's own moves repeatable, which the route by its moves alone (stage 10) depends on entirely, and which matter most to the map when there's no heading sensor (the results tables, [`../../../Software/Mapping/results/`](../../../Software/Mapping/results/)).

| Rank | Add-on | Gives the mission | Cost | This robot | Folder |
|---|---|---|---|---|---|
| 1 | **SwivelHips** (hip yaw, channels 5 and 23) | **Real turns on the spot**, set by servo angle instead of slipping: repeatable heading on any floor. Needs two more servos, printed parts, and new turn moves in the library (`yaw_left`, `yaw_right`: not written yet) | £££ | STLs downloaded | `SwivelHips` |
| 2 | **LiFePO4 battery** | Flat voltage: the same step length and turn at the end of a run as at the start; longer runs; power for the extra servos and sensors | ££ | Planned | `Battery-LiFePO4` |
| 3 | Gyro (HG-R01, PG-03, GY401) | Balance on uneven floors and while turning. Not a heading sensor in practice: roboBASIC can't integrate a rate reliably | ££ | Two, on gyros-head | `Gyro` |

### Scanning and reporting (still the stock controller; gyros-head)

| Rank | Add-on | Gives the mission | Cost | This robot | Folder |
|---|---|---|---|---|---|
| 1 | **Bluetooth serial module** (Hitec/Promi-ESD, or an HC-05 with a level shifter) | **The map link**: after each move the robot sends the move name and its readings to a PC, which builds the map. 4,800 baud is plenty for a few readings per step | £-££ | Yes (Current, gyros-head) | `Bluetooth` |
| 2 | **Head pan servo** (spare channel 10, 11 or 17) with the distance sensor on it | Turns one sensor into a **scanner**: 5-9 readings per stop instead of 1. The biggest single gain for mapping on the stock controller | ££ (one more HSR-8498HB, or a small servo) | On gyros-head: a pan servo on ch 10 carrying the Sharp IR | `Head-Pan-Tilt`, `Extra-Servos` |
| 3 | **Compass**: the **CMPS14** (the CMPS03's successor, read the same way), bit-banged I2C in roboBASIC | **Absolute heading** after every turn. Indoors, steel and the servo motors disturb it: mount it away from the servos, check it against a protractor. Bench-test the I2C link first | ££ (about $41) | On gyros-head (the CMPS compass) | `Compass-CMPS03` (CMPS14 notes and alternatives) |

### A modern sensor head (ESP32 beside the stock controller; in no variant yet) — **recommended path**

Keep the MR-C3024 doing what it's proven at (running the tested moves) and add an **ESP32
"sensor head"** that does the sensing, maths and map. The ESP32 drives the robot through the
same **ERX** serial input the Bluetooth gamepad uses: `Owner-Safe-Start.bas` already turns
codes on ERX into moves (`ERX 4800, BtKey, ...`), so the ESP32 just "presses buttons", and
the MR-C3024's firmware and moves stay untouched. One small program change is needed: after
each move the robot should send a "done" line on ETX (it sends telemetry lines already, so
this is a few `ETX` statements), so the ESP32 knows when to take its readings.

| Rank | Part | Gives the mission | Cost | Notes |
|---|---|---|---|---|
| 1 | **ESP32-S3** (e.g. Seeed XIAO ESP32-S3) | Floating-point maths, the map on board, **Wi-Fi** to a PC or phone, Bluetooth | £ | Replaces the Bluetooth module on ERX/ETX. Check the logic levels: ESP32 is 3.3 V |
| 2 | **IMU with heading fusion** (BNO085 / BNO08x) | **Heading to about a degree or two** over a run, from its gyro (game rotation vector: no magnetometer, so no magnetic disturbance). Also tilt and fall detection | ££ | The single most useful sensor for mapping |
| 3 | **Multi-zone ToF** (VL53L5CX: 8×8 zones, about 63° field, up to 4 m) or single ToF (VL53L1X: up to 4 m, narrow) | 64 distance readings per look, no pan servo needed; or a cheap narrow ranger | £-££ | A few grams; on the head |
| 4 | **Small 2D LiDAR** (LDROBOT LD06 / LD19 class: 360°, about 12 m, about 45 g) | A full 360° ring of distances at every stop: real **scan-matching** maps | ££ | Mount it on top of the head, clear of the arms. Check the current datasheet and the weight against the tip-over check |
| 5 | Per-limb current sensing (INA226) | Touch sensing far better than servo positions | ££ | `Per-Limb-Current-Sensing` (designed for the ESP32 controller) |

### Later variants

| Add-on | Gives the mission | Folder |
|---|---|---|
| **ESP32 controller** replacing the MR-C3024 | Walking generated on the fly (any step length or turn), all sensors on one board | `Controller-Upgrade-ESP32` |
| **Camera** (ESP32-S3 with camera) + printed **AprilTag** markers on the walls | Position fixes: each time it sees a marker it knows exactly where it is | (not yet in the project) |
| **Mk II** smart bus servos + sensing feet | Load and position feedback in every joint; rough ground; feeling the floor | `RoboNova-MkII-Bus-Servos` |

### Not much help for this mission

| Add-on | Why | Folder |
|---|---|---|
| Dart launcher | Wider, heavier on one side, locks out the floor moves: **off for the course** (off since 2026-11-29; `DartFitted = 0`). Stage 16 (Launches things) is its stage | `Dart-Launcher` |
| Gripper hands | Not needed for the course (could carry a "flag" to the finish); stage 15 (Handles things) is theirs. A grip on each hand on Current | `Gripper-Hands` |
| Speech, voice recognition, light, sound | Fun extras; sound could start a run on a clap | `Speech-Module`, `Voice-Recognition-VRbot`, `Light-Sensor`, `Sound-Sensor` |
| RC receiver, 2.4 GHz gamepad | Driving by hand: useful in Get it working only (stages 1-8) | `RC-Receiver`, `Wireless-Controller-2.4GHz` |

## Optional extras (branches off the main stages)

Independent of each other. Position fixes have their own page: [`Positioning.md`](Positioning.md).
"Sim": whether it's in the results tables ([`../../../Software/Mapping/results/`](../../../Software/Mapping/results/), each variant 30 runs, with ranges), where its numbers are.

| Extra | Gives | Fits after | Sim |
|---|---|---|---|
| **Down-facing IR "cliff" sensors** on the shins | Stops before a table edge or step. Cheap; **the best safety add-on** | With a front distance sensor (Current) | (not a mapping sensor) |
| Floor IR line sensors | Follows a tape line: a sensor-guided route (stage 10) | Its own variant | |
| Two sonars angled ±30° (fired in turn) | Which side an obstacle is on, without a pan servo | The two-sonars variant (the MaxSonar add-on, two sensors at ±30°) | In the results: barely better than one sonar |
| Sonar + IR together | Sonar sees glass and dark surfaces that IR misses; IR gives the sharp edges | With a turning head (gyros-head) | |
| **Laser rangefinder** (TFmini class, about 12 m, narrow beam) on the pan servo | A long-range IR replacement | The laser-head variant | In the results: as good as IR on the pan servo; the range matters in bigger rooms |
| Whiskers or foot pressure sensors | Touch far better than servo positions | A touch variant, for stage 11 (Map) | |
| **Position fixes**: overhead camera, IR beacons, Lighthouse, UWB... | Absolute position (and heading) | The uwb variant (and head-beacons, head-camera) | **The best results of all**: see `Positioning.md` |
| ESP32-S3 camera | Markers, colour targets ("walk to the red box") | With the ESP32 head | |
| Laser line + camera (structured light) | A 3D slice ahead: sees low obstacles the chest sensors miss | With the ESP32 head | |
| Floor optical-flow sensor (PMW3901) | Measures slip directly; experimental on a biped | With the ESP32 head | |
| Thermal camera (MLX90640) | A "find the warm target" search-and-rescue task (stage 12, Find) | With the ESP32 head | |
| **Raspberry Pi Zero 2 W** companion | ROS 2 and real SLAM (slam_toolbox, Cartographer), the walking still on the MR-C3024 or ESP32 | For stage 18 (Runs in ROS 2) | |
| An old phone as the head | Camera, IMU, Wi-Fi and ARCore motion tracking in one (about 150 g: check the tip-over) | Its own variant (a big change: over 5% of its weight) | |
| GPRS / 4G | Reporting from anywhere: **outdoors only** (indoors, Wi-Fi or Bluetooth is simpler) | Later | |
| GPS | **No use indoors**; 2-5 m outdoors. RTK GPS (cm) is too heavy and costly for this robot | Later | |
| A second robot, or robot + phone | Sharing one map | Later | |

## Suggested buying order

1. **Nothing yet:** every stage starts on the stock variant, mapping by touch (stage 11). Measure first (`Stock-Robot.md`).
2. **Distance sensor + tilt sensor.** This robot already has both (Current).
3. **LiFePO4 + SwivelHips** (a big change, so every stage again) if the route is the goal: they make the moves repeatable. For mapping alone they can wait: a heading sensor matters more.
4. **Bluetooth + head pan servo + compass** (gyros-head, with two gyros). This robot has the Bluetooth; add the pan servo and a heading sensor. In the simulator this is the biggest single gain.
5. **ESP32-S3 + BNO085 + VL53L5CX** (the ESP32 head, its own variant): the big step for mapping; ££ to £££ in total.
6. **LiDAR** if the ToF maps aren't good enough; **SwivelHips** if the turns are the limit.

**At any point:**
- **Cliff sensors**, for safety.
- If you control the course, an **overhead camera** (an old phone on a tripod: almost free)
  for scoring, and **IR beacons + an IR camera** on the robot. In the simulator, that pair
  beats everything else (`Positioning.md`).
