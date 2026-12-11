# The RoboNova's mission: from a stripped-back RoboNova to ROS 2, on film

**Series 1 of the project's mission** ([`../../../Mission/`](../../../Mission/README.md): software that
controls all of these home robots). **The RoboNova's part: get this kind of robot working in
that software first.**

**Goal:** take a Hitec RoboNova-1 back to **stock**, then build it up again, one step at a
time, until it can
1. **run an obstacle course**: walk, turn, side-step and get past obstacles, first by script,
   then on its own; and then
2. **map an unknown space**: walk into an area it hasn't seen, find the walls and obstacles,
   and produce a map of it, ending back where it started;
3. and finally **hand over to ROS 2**, the standard robot software, once its sensors are good
   enough for it.

**Every step is filmed**, from the stock robot doing it badly to confident steps and a
finished map, so the videos show what each change actually did.

It's a good challenge for a 2005 hobby humanoid because the robot has none of the things
mapping normally relies on. It has no wheels to count, no way to turn on the spot (no hip
yaw), and no sensors at all as stock. It goes through the 18 stages every robot shares; each
add-on fitted makes a **variant** that goes through them again, and the project records how much
each add-on actually helps.

**The arc, in four parts:**

| Part | What happens | Stages (phase) | Software |
|---|---|---|---|
| **A. Strip back** | Take every add-on off, photograph and label it: the **Stock** variant, filmed as the baseline | before 1 | `../Getting-Started.md`, [`Strip-And-Rebuild.md`](Strip-And-Rebuild.md) |
| **B. Get it working** | Switch on, the probe over its link, power, zero, calibrate, its moves, against its simulation, then driven from the Control Room | 1-8 (Get it working) | `Get-It-Working.bas`, the check programs, the move library, the camera page, Control's Probe part |
| **C. Use it, then use it advanced** | Dance, the route, mapping (by touch on Stock, then by each variant's sensors) and finding; then its limits, harder moves, the grips and the dart launcher. Add-ons come back as variants (Current, gyros-head, ...), each redoing the stages it changes | 9-12 (Use it), 13-16 (Use it advanced) | `Mapping-Robot.bas` + the PC/phone mapper (`rnmap`) |
| **D. Hand over to ROS 2** | Its ROS 2 description from what the stages recorded; then slam_toolbox, Nav2, RViz, on a variant with a modern sensor head or a Pi | 17-18 (Hand over) | ROS 2 ([`Mapping.md`](Mapping.md), "Should the project use ROS 2?") |

Strip-down and rebuild order: [`Strip-And-Rebuild.md`](Strip-And-Rebuild.md). What to film
at each step, and how: [`Filming.md`](../../../Mission/Filming.md).

**The other series** (two arms, then any robot, ending in a spider) and the overview video:
[`../../../Mission/`](../../../Mission/README.md).

**Where it has got to:** each variant's status on every stage (PC-tested, simulated, robot-tested with a date) is
in [`../Variants/`](../Variants/), shown on its project page in the Control Room and in the
[robot table](../../../README.md#the-robots). The numbers on these pages come from the simulation model
(`../Simulation/`) until a stage measures them on the robot; simulated rankings are provisional until then.

| Read | For |
|---|---|
| [`Strip-And-Rebuild.md`](Strip-And-Rebuild.md) | Part A: taking this robot back to stock, and the order to build it back up |
| `Mission/Overview-Video/` (kept on the PC, not published yet) | The home-page trailer: the real course, its simulated copy, the robot's first steps (falling over, power, the first models); shots to film, voice-over, recording |
| [`Filming.md`](../../../Mission/Filming.md) | The video series: what to film at each stage, the standard shots, and the camera page that records with a tracking overlay |
| [`Stock-Robot.md`](Stock-Robot.md) | What the stock RoboNova can do for this, and its hard limits |
| [`Addons.md`](Addons.md) | Add-ons ranked by how much they help the mission, stage by stage |
| [`Courses.md`](../../../Mission/Courses.md) | **Easy, medium and hard courses** for robots that move (wake up and show off; a gymnastics mat; the obstacle course) and for arms (reach; pick and place; draw and map), plus the **walk styles and moods** |
| [`Obstacle-Course.md`](Obstacle-Course.md) | The course: elements, sizes, how to build it from cardboard and tape, scoring |
| [`Mapping.md`](Mapping.md) | How the mapping works at each stage: position estimate, sensors, map, exploring |
| [`Positioning.md`](Positioning.md) | Knowing where the robot is: on-robot sensors, a base home unit, or course alterations (what works if you can't touch the course), with simulated results |
| [`Calibration.md`](Calibration.md) | The filmed calibration routine: one session that measures the real robot's joints, steps, turns, speed, touch and sensor |
| [`Checks.md`](Checks.md) | **Power, Zero and Calibrate** (stages 3-5): filmed checks, four programs, each with its program, and how the camera page breaks their videos down into steps |
| [`Power-Test.md`](Power-Test.md) | The bench power test: what the robot draws holding still and moving its legs and arms, lying on its back, read off the watt meter |
| [`Arms.md`](../../../Mission/Arms.md) | A side branch, in plan: the same software for robot arms (shared drivers, body description and move library; arm checks and tasks to write), starting with the RoboNova's own arm |

**Optional branches:**
- cliff sensors, a laser rangefinder, two angled sonars, cameras, thermal, a Pi or a phone
  as the brain, outdoor GPRS and GPS: the extras table in [`Addons.md`](Addons.md)
- position fixes: [`Positioning.md`](Positioning.md).

**Software:**
- `../Programs/current/Mapping-Robot.bas`: the robot's side of mapping, driven one letter
  per move over Bluetooth
- `../Programs/current/Calibration.bas`: the calibration routine
- `../../../Software/Mapping/run_robot.py`: the PC side, live.

All three are PC-tested; what has run on the robot is in its stage notes (`Calibration.bas` has: [`Checks.md`](Checks.md)).

## The stages

The 18 stages every robot goes through ([`../../../Software/stages.json`](../../../Software/stages.json),
proposal 0048), in their four **phases**, and how the RoboNova does each. New hardware isn't a stage:
it makes a **variant** (below), which goes through the stages again where its add-ons change them.
Its variants and their notes on each stage, with their status, are in [`../Variants/`](../Variants/);
the simulator runs each variant as its add-ons say (`../../../Software/Mapping/rnmap/fit.py`). Each stage has a
test. Pass it before going on.

| Stage | It can | Course test |
|---|---|---|
| ***Get it working*** | | **Stages 3, 4 and 5 are filmed checks**, each with its own program: pick it in the camera page, which breaks the video down into its steps ([`Checks.md`](Checks.md)) |
| **1. Switch on** | Switch on from its pack, nothing hot; its overall height, width and depth and its weight measured, then ticked on its project page (proposal 0061) | `../Getting-Started.md`, parts 1 to 3; the Measure dialog |
| **2. Native program control: roboBASIC** | `Get-It-Working.bas` compiled and downloaded, over the Bluetooth module (Current, gyros-head): ALL OFF tried first, then the round trip and dropouts over five minutes with every servo off, then Control's probe finds each servo, nudges each joint and reads each sensor, filmed; the body drawing signed off. Stock has no link, so it's held here (proposal 0109, Decision 0058): its stage 1 is filmed, the series goes on from stage 2 on Current | `Get-It-Working.bas` and the probe ([`../Software/roboBasic/`](../Software/roboBasic/)) |
| **3. Power** | On its back: hold still, fold and straighten the legs, lift them, move the arms, measuring what it draws and whether the voltage sags; warn before the pack is low | `Power-Test.bas`: [`Power-Test.md`](Power-Test.md); the Control Room's battery warnings, checked against the watt meter |
| **4. Zero** | Stand level and upright, left matching right | The zero-point check: the Probe's *Filmed checks* (in `Get-It-Working.bas`), or `Zero-Check.bas` on Stock: [`Checks.md`](Checks.md) |
| **5. Calibrate** | First walk and turn without falling, roughly how far; then a known distance per walk and a known turn per turn command on *your* floor | The simple calibration and the speed test (the Probe's *Filmed checks*, or `Calibration-Simple.bas` and `Speed-Test.bas` on Stock: [`Checks.md`](Checks.md)), then the filmed calibration routine (`Calibration.bas`, [`Calibration.md`](Calibration.md)); then walk 1 m straight and turn 90° (measure the error) |
| **6. Its moves** | Every move in its library (the rebuilt moves: Decision 0027, proposal 0004), getting up after a fall among them, run without a fall | Each move, filmed, against its balance check and physics result |
| **7. Matches its simulation** | Run one script in the physics simulation and on the robot, and compare where it went, how long it took and what it drew | The scripted course's script, filmed, against its simulated run; the differences fed back into the model |
| **8. Talks to the Control Room** | On Current and gyros-head: driven from the Control Room for a minute on the mat, over the link stage 2 proved (proposal 0109; its driving test, the stop timed in mid-move, is 0109's C1) | `Get-It-Working.bas` and the probe ([`../Software/roboBasic/`](../Software/roboBasic/)) |
| ***Use it*** (its types of use: what it senses is its variant's) | | |
| **9. Dance** | A routine of its moves, start to finish, no sensing (`dances.json`) | A dance, filmed, without a fall |
| **10. Route** | Follow a set course point by point; on stock, from memory (dead reckoning) | Course A (open), then B (gates) |
| **11. Map** | Explore an unknown space, map it and get home: on stock by touch (its arms and servo positions), then by each variant's sensors | Course C (one hidden box, stop on contact), then **map the unknown space** (arena E), then arena E+ |
| **12. Find** | Reach a finish it knows only the place of, and get back | Arena E's door |
| ***Use it advanced*** | | |
| **13. Finds its limits** | Its fastest walk and turn, furthest lean and heaviest load, found a step at a time: the spec for its advanced moves | Each limit filmed and written down (hazard M3: on the mat, on the floor) |
| **14. Advanced moves** | Moves beyond the library's basics: faster, longer or more dynamic, each checked for balance and in the physics like stage 6 | Each new move, filmed, without a fall |
| **15. Handles things** | On a variant with a grip (Current, gyros-head; greyed on Stock): grip, carry and place something light | To agree (no course test yet) |
| **16. Launches things** | On a variant with the dart launcher (none now; greyed): launch a dart at a target, by hand only, set up as hazard G1 says | To agree (no course test yet) |
| ***Hand over*** | | |
| **17. Described in ROS 2** | Its model loads in RViz with every frame, generated from what the earlier stages recorded, and its joints move from a recorded run (proposal 0050) | The launch test passes; RViz shows a recorded walk |
| **18. Runs in ROS 2** | slam_toolbox and Nav2 map and plan instead of `rnmap` (on the ESP32 head's variant, or with a Raspberry Pi companion) | Map arena E+ through ROS 2 |

### Its variants

Each is the robot with some of its add-ons ([`../Addons/`](../Addons/README.md), each a real part with
its `addon.json`), made from another; it keeps that one's results on every stage its add-ons don't
change, and a big change (a controller, a body or power change, a channel its moves use, or over 5%
of its weight) starts every stage again ([`Software/addons.py`](../../../Software/addons.py)). Three,
since 2026-11-27: as bought, as it is now, and one step up. The other add-ons (the LCD backpack, the
LiFePO4 pack, SwivelHips, the ESP32 head, the low sensors, UWB) stay in `../Addons/` for a variant to use later.

| Variant | Made from | Adds | Redoes |
|---|---|---|---|
| **stock** | | nothing: 16 servos, the MR-C3024, the NiMH pack | everything (the first) |
| **current** (main) | stock | as it is now (checked 2026-11-29): a grip on each hand (ch 9, 15), the 2009 LCD (held off the robot) and sensors (tilt AD0, LED pair AD1, light AD2, MaxSonar AD3), Bluetooth; the dart launcher came off on 2026-11-29 | everything (its add-ons are over 5% of its weight) |
| gyros-head | current | two balance gyros (AD0 + AD4, AD2 + AD6), the CMPS compass, a turning head (pan servo on ch 10 with the dart launcher's Sharp IR, AD7); the tilt sensor moved to AD5; the light sensor and the IR receiver off | everything (ch 10, which its moves use; over 5% of its weight) |

**Where it gets hard:**
- **Stage 10 (Route):** turning. With no hip yaw the robot turns by shuffling its feet and letting
  them slip, so a "90° turn" is different on carpet, wood and tiles. The SwivelHips add-on fixes the cause (in no variant now).
- **Stage 11 (Map):** heading. Every map error grows from a wrong idea of which way the robot is
  facing, so the first sensor worth adding for mapping is one that measures heading.

**Try it in the simulator first.** `../../../Software/Mapping/` runs every variant in a simulated arena and
scores its maps; the numbers are in the results tables ([`../../../Software/Mapping/results/`](../../../Software/Mapping/results/),
30 runs each, with ranges). In them, the biggest gain is a narrow sensor on a pan servo (as on gyros-head), then a
heading sensor; SwivelHips helps most when there's no heading sensor, and for the route by its moves alone.

## How the rest of the project fits

| Part | Use in the mission |
|---|---|
| `../Getting-Started.md` | Stage 1 (Switch on), and on into 2: inspect, charge, power up, connect, calibrate zero points |
| `../Programs/current/Owner-Safe-Start.bas` | A safe start-up, fall detection and get-up, and a working **sonar walk** (key 2): the starting point for mapping with a distance sensor (Current) |
| `../Simulation/moves/` | The **move library** (every move checked for tipping over), distance-per-move estimates, playback of any move |
| `../Simulation/urdf/` | Robot model for a physics simulator: practise the course before risking the robot |
| `../../../Software/Control-Room/Robot-Camera/` | **Film every stage**: records video with an overlay that tracks the robot (two coloured stickers) and gives its position and heading in cm; saves the track for measuring steps and turns |
| `../Software/roboBasic/` | Its roboBASIC programs' makers: `Get-It-Working.bas` for the Control Room's Probe (stage 2 on), and the check programs (the show-me probe is parked: its 0076) |
| `../../../Software/Control-Room/Robot-Probe/` | **Learn the robot** (stage 8, and stages 2 to 4 over the link on a variant that talks back): find which channels have servos and sensors, and jog each joint beside the robot drawn live. Works for other robots too |
| `../../../Software/Mapping/` | **Mapping simulator**: practise and score every stage's mapping in a simulated arena; the same mapper will run against the real robot. Robot-agnostic: each robot is a profile in its folder, with example humanoid, car, spider and quadcopter robots (`../../../Humanoid/Example-Humanoid/`, ...) |
| `../Addons/` | Every add-on, with wiring and code; `Addons.md` here ranks them for the mission |
| `../Addons/Controller-Upgrade-ESP32/` | The ESP32 head and controller: the ESP32 carrier, IMU and wiring |
| `../Addons/RoboNova-MkII-Bus-Servos/` | A later variant (a big change): smart servos with position and load feedback, sensing feet |
| `../Docs/Previous-Owner-Robot.md` | Background: what this particular robot came with (LCD, sensors, dart launcher) |

**This robot vs a stock one:** the robot this project started from has many
add-ons fitted (its current variant): a chest sonar, a tilt sensor, an LCD, a Bluetooth module and gamepad, a
gripper and a dart launcher carrying a Sharp IR sensor. **Part A takes them all off**
([`Strip-And-Rebuild.md`](Strip-And-Rebuild.md)), so the series starts from a genuine stock
robot. They come back as variants ("Its variants", above): Current is the robot as it is now; gyros-head adds the
gyros, the compass and a turning head; the LiFePO4 pack, SwivelHips, the ESP32 head and the dart launcher wait for a
variant of their own (the dart launcher last, or not at all: it makes the robot wider and heavier on one side, and
locks out the floor moves).

## First steps

1. **Part A:** strip the robot back to stock, photographing and labelling everything
   ([`Strip-And-Rebuild.md`](Strip-And-Rebuild.md)), and film the stock baseline
   ([`Filming.md`](../../../Mission/Filming.md)).
2. **Stages 1 and 2 (Switch on, Native program control):** `../Getting-Started.md`, then, on a variant with the
   Bluetooth module, `Get-It-Working.bas` over it: ALL OFF first, the five-minute link test with every servo off,
   then Control's Probe part checks each channel and sensor (proposal 0109; Stock is held at stage 2).
3. **Stage 5 (Calibrate):** build course element A (a 1 m taped lane) and measure, on your floor:
   - distance per `forward_walk`, `backward_walk` and side-step
   - degrees per `left_turn` and `right_turn` (the number that matters most).

   Ten repeats each; write the averages and spread into `Stock-Robot.md`. The camera page's
   tracking overlay can measure these from the video.
4. **Decide the next variant** from `Addons.md`. For mapping, a heading sensor plus a
   scanning distance sensor beats anything else (gyros-head has both).
