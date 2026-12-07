# Knowing where the robot is: positioning options

Mapping errors grow from not knowing exactly where the robot is, and above all **which way
it faces**. The options below are split by **what you need control of**:
- **On the robot only:** works in any space, including a course you can't touch.
- **Base home unit:** one hub you bring and stand at a known spot (for example by the
  door), without changing the course.
- **Course alterations:** things placed around or on the course.

Accuracies are rough figures for this scale; check current datasheets before buying.
"Simulated" rows were run in `../../../Software/Mapping/` (10 runs each, arena E+ = 2 × 2 m with a
dead end).

## 1. On the robot only: works anywhere

These slow the drift, but on their own they never give an absolute position. Coming back to
the start door is the only "fix".

| Option | Gives | Accuracy | Notes |
|---|---|---|---|
| **IMU** (BNO085) | Heading | About 1-2° over a run | the ESP32 head. The best single sensor for mapping |
| **Compass** | Heading | A few degrees, plus a local bias | a turning-head variant (gyros-head). Steel and motors upset it |
| Wall alignment | Heading | Good in square rooms | From distance readings along a wall |
| **LiDAR scan matching** | Position and heading | A few cm | The esp32-lidar variant. The best of this group |
| Camera visual odometry or SLAM | Position and heading | Varies | Needs Pi- or phone-class computing |
| Floor optical-flow sensor (PMW3901) | Slip, distance | ? | Experimental on a biped: the body bobs |
| An old phone as the head | Position and heading (ARCore tracking) | Good | About 150 g: check it with the tip-over check |

**Simulated** (the numbers: [`../../../Software/Mapping/results/`](../../../Software/Mapping/results/), 30 runs each, with
ranges): IR on a pan servo with a compass (as on gyros-head) gets home about as close as a LiDAR with an IMU; without
any heading sensor it ends up several times further away, and much further in a bad run.

## 2. Base home unit: one hub at a known spot

| Option | Gives | Accuracy | Notes |
|---|---|---|---|
| **Overhead camera** (tripod or ceiling) + an AprilTag on the robot's head | Position and heading | About 1 cm, 1° | Needs a view over the whole space. Also the ground truth for scoring real runs |
| **Lighthouse** (SteamVR base station v2) + TS4231 photodiodes on the robot | Position (and heading with two receivers) | Millimetres to about 1 cm | Line of sight; one station works, two are better. Decoding on an ESP32 is the work |
| **Hub LiDAR** (LD06 class) watching a reflective band on the robot | Position | About 1-3 cm | The robot carries only tape; boxes can hide it |
| Single-anchor UWB with angle of arrival | Position | About 10-30 cm | Costly and complex |

**Simulated** (overhead camera, the head-camera variant): wall error **5 cm**, 4.8 of 5 boxes found, home
within a median **9 cm** and **12 cm at worst**. Of everything simulated, only the IR beacons
did as well.

## 3. Course alterations: things placed around the course

| Option | Gives | Accuracy | Notes |
|---|---|---|---|
| **IR LED beacons** on the walls + an IR tracking camera on the head (DFRobot SEN0158 / Wiimote camera) | Position and heading | About 1-3 cm | Cheap and light: the best value fitted to the robot |
| AprilTags on the walls + a head camera | Position and heading, when one is in view | About 1 cm | A later camera variant |
| Ultrasonic beacons (Marvelmind kit) | Position | About 2 cm (claimed) | Ready-made; the robot carries a small beacon |
| **UWB anchors**, 3-4 round the room (DWM3000 class) | Position only | About 10 cm | No heading: see the simulated result |
| Printed codes on the floor + a down-facing camera | Position | About 1 cm, when one is in view | Awkward on a bobbing biped |
| Tape lines + floor IR line sensors | A path to follow | | A guided course rather than mapping |

**Simulated:**
- **IR beacons (head-beacons):** wall error **4 cm**, all boxes found, home within a median **8 cm**,
  **14 cm at worst**.
- **UWB without a heading sensor (head-uwb; the RoboNova's uwb variant):** a big help (median return 15 cm against 58 with no
  fixes at all), but its maps are a little worse than the beacons', because it gives no
  heading.

## Accelerometers: why they can't give position on their own

An IMU measures acceleration and rotation. Turning acceleration into position means adding
it up twice, so any small error grows with the **square of the time**:
- position error ≈ ½ × bias × time²
- a good phone-class accelerometer still has a bias of around 0.02 m/s² (2 mg) after
  calibration
- so after 10 s it's about **1 m** out; after a minute, about **36 m**.

Tilt makes it worse: lean 1° and gravity leaks in as a false 0.17 m/s². A walking robot leans
on every step.

**What inertial sensors are good for:**
- **Heading (the gyro):** errors grow only with time, not time², and a gyro with a
  magnetometer (BNO085) stays within a degree or two. This is why the IMU is the ESP32 head's
  pick: heading is the mapping problem.
- **Falls, bumps and slips:** sudden jolts are easy to see.
- **Short gaps:** between other fixes, a fraction of a second at a time.

**The one trick that makes walking + accelerometers work:** a shoe-mounted IMU (the OpenShoe
project, for people) knows the foot is **standing still** at each step and resets its speed
to zero ("zero-velocity updates"). That keeps errors to roughly 1 % of the distance walked.
The RoboNova stands still between every library move, so the same trick applies to it. But
it would only roughly match the move library's own distances (about 1 cm per step). Its real
use would be **spotting slips**, when a step didn't go where the library says. An esp32-variant
experiment, with the IMU on a foot or the hips.

## Hand-held units: measuring the course by walking round it

There's no hand-held box that knows its position from accelerometers alone, for the reason
above. Hand-held mappers combine the IMU with a camera or a LiDAR:

| Unit | How | Accuracy | Cost | Use here |
|---|---|---|---|---|
| **A phone with ARCore / ARKit** (measuring and scanning apps) | Camera + IMU ("visual-inertial odometry") | About 1-5 cm over a room | The phone you have | Walk the course and measure it: the **reference map** to score the robot's map against, instead of a tape measure |
| **An iPhone or iPad Pro with LiDAR** (3D scanning apps) | LiDAR + camera + IMU | About 1-2 cm | A Pro model | The same, with a 3D model of the room and boxes |
| Intel RealSense T265 tracking camera | Two cameras + IMU, built in | About 1 % of distance | Discontinued; second-hand | Robot-mounted or hand-held position |
| Build-your-own LiDAR + IMU rig (Unitree L2 or Livox Mid-360, open-source software) | LiDAR-inertial SLAM | A few cm | From about $420 for the sensor, plus a computer and battery | A research-grade hand-held scanner; overkill here (below) |
| Ready-made hand-held scanners (FJD Trion P1, XGRIDS Lixel K1) | LiDAR SLAM | About 1-3 cm | About $4,000-14,000 | Builders and surveyors (below) |
| Survey scanners (Leica BLK2GO, GeoSLAM ZEB Horizon) | LiDAR SLAM | Millimetres to about 1 cm | About $35,000-60,000 new | Professional surveying (below) |

### Hand-held LiDAR scanners in more detail

All of them work the same way. A spinning laser rangefinder takes hundreds of thousands of
distance readings a second, an IMU tracks the hand's quick wobbles between them, and software
matches each new scan to the map so far. The result: a 3D point cloud of the space, and the
scanner's path through it.

Prices are from reseller listings in November 2026, in US dollars. They vary a lot by seller
and region: get a quote before buying.

**1. Build your own: from about $420 for the sensor.** Add a small computer (for example an
NVIDIA Jetson Orin Nano), a battery and a handle. Expect Linux, ROS and some patience.

| Sensor | Price | Notes |
|---|---|---|
| [Unitree L2](https://www.unitree.com/L2/) | $419 (Unitree's price) | 360° × 96° view, 30 m range, 230 g, IMU built in. Open-source mapping software from Unitree ([Point-LIO](https://github.com/unitreerobotics/point_lio_unilidar)) |
| [Livox Mid-360](https://store.vertexunmanned.com/products/livox-mid-360) | About $750-1,350 | The usual sensor for DIY scanners, with FAST-LIO2 or FAST-LIVO2 |

Open-source designs to copy:
- **Mandeye:** open-hardware hand-held mapper on a Mid-360; processing software HDMapping,
  MIT licence ([paper](https://www.ippt.pan.pl/repository/open/o9343.pdf),
  [article](https://www.sciencedirect.com/science/article/pii/S235271102300314X)).
- **LIV-Eye** (HKU): LiDAR + IMU + camera, about $700 for the kit by its authors' figures
  ([GitHub](https://github.com/hku-mars/LIV_handhold_2)).
- A research design built around a Mid-360 and an Android phone, under $2,000
  ([arXiv](https://web3.arxiv.org/pdf/2506.15983)).

**2. Ready-made hand-held scanners: about $4,000-14,000.** Much the same parts as tier 1, in
a finished product with polished software.

| Scanner | Price new | Used |
|---|---|---|
| FJD Trion P1 | $3,999 direct by one dealer's figure ([SLAM Nerds](https://slamnerds.com/blogs/fjd-trion/trion-scanner-buyers-guide)); about $7,750-8,500 from most resellers | From about $2,000 |
| XGRIDS Lixel K1 | About $12,500-13,700 ([Rapid Scan 3D](https://www.rapidscan3d.com/products/lixel-k1)), plus around $2,000 a year for its processing software (a 2-year-old forum report) | About $4,500 |

**3. Survey scanners: about $35,000-60,000 new.** Professional tools, with support and
accuracy reports for legal surveys.

| Scanner | Price new | Used |
|---|---|---|
| Leica BLK2GO | About $55,000-59,000; €45,000-50,000 in Europe ([3Dsurvey test](https://3dsurvey.si/7-slam-scanners-put-to-the-test/)) | |
| GeoSLAM ZEB Horizon | About $37,000-42,000 | About $9,000-15,000 |

**Why none of them suits this project:**
- **Measuring the course:** for a 2 × 2 m arena, a phone scanning app or a tape measure gives
  centimetres for nothing. A $400+ rig only pays off for whole rooms or buildings.
- **On the robot:** the Unitree L2 alone is 230 g, a large share of a robot of about 1.3 kg,
  and it would sit high on the head. The esp32-lidar variant plans a small 2D LiDAR (LD06 class) instead.
- **Later:** for a wheeled robot, or a bigger walker mapping a whole house, an L2 or Mid-360
  with Point-LIO or FAST-LIO, alongside ROS 2 (`Mapping.md`), is the natural next step.

**For this project:**
- **Best use: ground truth.** Walk the course with a phone scanning app and export the
  floor plan. That's the "true" map the robot's map is scored against. Faster than measuring
  by hand, and it works on a course you can't change.
- **On the robot:** the phone-as-head option in the table at the top (ARCore tracking),
  heavy at about 150 g, so check it with the tip-over check. The software would treat its
  position like any other fix (an `L` line).
- **A hand-held unit the robot can see:** not needed. The overhead camera and the IR beacons
  do that job better.

## Too coarse at this scale

- Bluetooth signal strength: 1-3 m
- Wi-Fi round-trip timing (ESP32 FTM): about 1-2 m
- Bluetooth direction finding: about 10-50 cm, with costly kits
- GPS: nothing indoors; 2-5 m outdoors.

## Which to choose

| Situation | Choose |
|---|---|
| Your own course | **Overhead camera** for scoring (it's needed anyway), plus **IR beacons + IR camera** for the robot to use |
| A course you can't change, but you can stand a hub at the door | **Lighthouse** at the door (or the overhead camera, if a tripod can see the whole space) |
| No control at all | **IMU + LiDAR scan matching** (the esp32-lidar variant) |

**The lesson from the simulator:** a fix that gives **heading** as well as position is worth
far more than position alone.
