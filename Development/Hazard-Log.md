# Hazard log

What could go wrong, how bad it would be, and what prevents it: for people, the robot, and
the project. Started 2026-11-14. Review it when adding hardware, a power source, a new kind of
move, or anything that moves on its own; add a row for anything new.

**Severity:** **High** = injury or fire, or losing a part that can't be replaced (the
controller; the HSR-8498HB servos are discontinued). **Medium** = damage that can be repaired
or replaced. **Low** = a nuisance.
**Likelihood:** how likely without the controls.

## Power and batteries

| # | Hazard | Severity | Likelihood | Controls | Where |
|---|---|---|---|---|---|
| P1 | **Short circuit while re-terminating a battery pack:** the iron or a strand bridges both bare wires | High (fire, burns) | Medium | Cut and solder one wire at a time; never let the bare ends meet; pack at storage charge; work away from anything that burns | `Humanoid/RoboNova1/Addons/Battery-LiFePO4/` |
| P2 | **Charging a LiFePO4 pack in the wrong mode** (LiPo or NiMH) overcharges it | High (fire) | Low | LiFe mode, 3.6 V per cell; never charge unattended; charge on a fireproof surface or in a bag | `Humanoid/RoboNova1/Addons/Battery-LiFePO4/` |
| P3 | **Reversed polarity at the robot plug** | High (controller) | Medium | XT30 plugs are keyed; check + and − with a multimeter against the old pack before the first power-up | `Humanoid/RoboNova1/Addons/Battery-LiFePO4/`, `Development/Testing.md` |
| P4 | **Capacitor fitted backwards, or under-rated** | Medium (it can burst) | Low | Striped side (−) to black; voltage rating at least 8.4 V; meter check before power | `Humanoid/RoboNova1/Addons/Battery-LiFePO4/` (lead 4) |
| P5 | **Bench supply set too high**, or **bench supply and battery connected together** | High (servos, controller) | Low | Set 7.0 V and a low current limit *before* connecting; one source at a time (the harness diagram says so) | `Humanoid/RoboNova1/Addons/Battery-LiFePO4/` |
| P6 | **A stalled or overloaded servo** draws too much current | Medium (servo, wiring) | Medium | 10 A fuse in the robot lead; watch the watt meter on new moves; switch off a servo that's straining (the probe shows the gap between target and position) | `Software/Control-Room/Robot-Probe/` |
| P7 | **Soldering** burns and fumes | Medium | Medium | Iron in its stand; ventilation; heat-shrink with a hot-air blower, not a flame near batteries | |
| P8 | **Running the pack flat:** a brown-out mid-move drops the robot, and running a pack past empty shortens its life | Medium (a fall, the pack) | Medium | The Control Room warns at each pack's `warn_v` and stops exploring at its `stop_v`, from the robot's own battery reading (`Humanoid/RoboNova1/robot.json`, electrics; on the RoboNova that reading needs the AD6 divider, `Humanoid/RoboNova1/Addons/Voltage-Monitor/`, not yet fitted); the robot's programs also warn; a cell alarm at 3.0 V a cell on the LiFePO4 pack | `Software/Control-Room/js/remote.js`, `Humanoid/RoboNova1/Addons/Battery-LiFePO4/` |

## Movement

| # | Hazard | Severity | Likelihood | Controls | Where |
|---|---|---|---|---|---|
| M1 | **Servos jump at power-up** (switched on without reading where they are) | Medium (fingers, parts) | Low | `GETMOTORSET` before `MOTOR` in every program; servos start off or hold in place | `Development/Coding-Standards.md` |
| M9 | **A stepper arm's first moves go the wrong way or too far** (the joint directions and limits are published ranges, not measured; steppers don't know where they are at power-up) | Medium (fingers, the arm, what's on the table) | Medium | Moves only from the arm's checked library, 5° inside each limit; slow feed for first runs; home (or set by hand) before any move; table clear, hand on the power switch; Moveo G-code withheld until its axes are known | `Software/Arm/`, `Arm/Thor/robot.json`, `Arm/Moveo/robot.json` |
| M2 | **A new or flagged move tips the robot over** | Medium (parts) | Medium | Moves only from the balance-checked library; flagged moves stay "needs review" until tested with the robot held; the robot on a towel for leg tests | `Development/Testing.md`, `Humanoid/RoboNova1/Simulation/moves/` |
| M3 | **Falling from a height** (medium course, demos) | High (servos, controller) | Medium | Floor moves on a soft mat **on the floor**, never on a raised table. On the table top (`Software/Mapping/arenas/table_top.json`) a walking robot only stands or is held (stages 1-5); its walks (stage 6 on) are on the floor, and so are Finds its limits and the faster, more dynamic Advanced moves (every robot's stages 13 and 14): on the mat, a step at a time, a car on its stand first | `Mission/Courses.md` |
| M4 | **Pinched fingers** in a joint or the gripper | Medium | Medium | Servos off when handling; the probe's Hold mode; keep hands clear during moves | |
| M5 | **No way to stop it** | High | Low | Every program: IR Power key = all servos off; PC pages: ALL OFF and Esc (on Control, they reach the probe's controller too: one link, proposal 0055; a gamepad's ALL OFF button, which can't be given anything else, and a pad can't drive until it has been seen to press: proposal 0100); the remote in hand for first runs; stage 8, Talks to the Control Room (proposal 0095), is the first time the Control Room moves the robot: lying down, a hand near its switch, ALL OFF tried before anything else; Control's top bar, with ALL OFF, stays in view as the page scrolls; connecting on Real doesn't start a mapping session (which scans, and can move the robot) until stage 8 is robot-tested | `Development/Coding-Standards.md` |
| M6 | **The robot moves on its own over Bluetooth after the PC or link fails** | Medium | Low | One move per command letter, no continuous motion; it won't walk forward into something close; the Power key still works; stage 8 records the link's round trip and dropouts over five minutes (proposal 0095) | `Humanoid/RoboNova1/Programs/current/Mapping-Robot.bas` |
| M7 | **A printed SwivelHips spline slips** under load and a leg folds | Medium | Medium | Use a genuine Hitec horn on the drive side; test-fit one side first; print in PETG or ASA | `Humanoid/RoboNova1/Addons/SwivelHips/` |
| M10 | **A new joint built from spare brackets** (head, hips, waist, wrist, upper arm) **is driven into the frame, a cable or the other leg**: a stalled servo, bent brackets, a pinched or torn wire (a turning waist carries every leg cable and the battery lead); metal swarf and sharp edges when cutting or drilling the spare frames | Medium (servos, wiring, fingers) | Medium | Turn each new joint by hand with the servos off to find where it touches, and keep moves inside that; first moves with the robot held; the hip yaw about ±25° (thighs); a slack cable loop across the waist; cut and drill only the spare parts, with eye protection, deburr the edges and clear the swarf before fitting | `Humanoid/RoboNova1/Addons/Spare-Bracket-Joints/` |
| M8 | **A move the fitted add-ons can't take**: lying on the LCD backpack, landing on the dart launcher, a head servo snapped to centre | Medium (parts, a fall) | Medium | Every move lists the variants that can do it, worked out from what it needs and touches and what the fitted add-ons give and block (Decision 0046, proposal 0091 step 4); the Control Room's Move library filters by variant; the backpack rules out the tumbles; `backward_standup` still gets up with it on (physics: 8-11 N on the case); the physics shows which moves each variant tips over (`Humanoid/RoboNova1/Simulation/physics/results.md`) | the add-ons' `blocks` and `presses` (`Humanoid/RoboNova1/Addons/LCD-Display/`, `Addons/Dart-Launcher/`), `Software/Simulation/physics/weights.py`, `Humanoid/RoboNova1/3D-Models/LCD-Backpack/` |
| M11 | **A held gamepad stick keeps the robot moving** while nobody watches the screen, or after the pad or the page is gone | Medium (a fall, a collision) | Medium | A held direction sends its move again only after the robot's reply, never on a timer; nothing more when the pad is unplugged or the page is hidden (the page says so; the move in progress finishes, ALL OFF stops one part-way); the pad's ALL OFF button always stops; humanoids and the demo robots only at first, a flying robot never by default (Q2) | Proposal 0100; `Software/Control-Room/js/paddrive.js`, `test_gamepad.mjs` |

## The dart launcher

| # | Hazard | Severity | Likelihood | Controls | Where |
|---|---|---|---|---|---|
| G2 | **The dart launcher hits the body when the robot sits** (`sit_down_pose`: seen on the robot, 2026-11-19): a stalled servo, a cracked launcher or a knocked trigger | Medium (servos, parts; a cocked dart could fire) | High while it's fitted | Dart launcher off for the power test, the calibration and anything that sits or crouches; never cocked during tests. **Not caught by any check yet:** the physics has no self-collision (each part touches only the floor) | `Humanoid/RoboNova1/Mission/Power-Test.md`, `Software/Simulation/physics/physics.py` |
| G1 | **A dart in someone's eye** (the darts are rigid printed plastic, not foam: found 2026-11-15) | High | Low | Dart launcher off for courses and filming; the trigger (ch 16: the add-on's `"channel_names"` and `"never_grouped"`, which the makers read, so its number is typed once) moves only in the two dart moves (`dart_load`, `dart_fire`), never in a body move; no routine, course or mapping program may include them (the RoboNova's checks in the Control Room, *No dart moves in automatic programs*: shown on its Checks tab and as a ✗ on the Roost when it fails; no longer in `check_all.py` or CI since 2026-12-01, proposal 0099); the dances once set ch 16 to release (found 2026-11-14): now stripped and checked (the RoboNova's checks, *Dart trigger only in the dart moves*); the program loads and fires only on deliberate keys; never aim at people; eye protection when testing it; its stage is Launches things (stage 16, proposal 0093): greyed on every variant without the launcher, its to-do list starting with this entry's setup (target clear, no one in front, eye protection), the launch moves by hand only | `Development/Coding-Standards.md`, `Software/stages.json`, `Humanoid/RoboNova1/Addons/Dart-Launcher/`, `Development/Decisions/0012-dart-moves-and-naming.md`, `Humanoid/RoboNova1/Software/robot_checks.py` |

## RC cars (Car/)

| # | Hazard | Severity | Likelihood | Controls | Where |
|---|---|---|---|---|---|
| R1 | **The car keeps driving when the computer or link stops** (a microcontroller hangs holding a throttle voltage or pulse) | High (a 1/10 car at speed hits people or things) | Medium | One step per command, then neutral; a watchdog to neutral after about half a second of silence; the receiver's own fail-safe set to neutral throttle; the ESC checked to stop when its signal stops (the multiplexer passes none from a silent ESP32) | `Car/Tamiya-Baja-King/Control.md`, `Computer-Control.md` |
| R2 | **No way for a person to take over** | High | Low | A hand/computer switch (route 1b), the trainer switch (1a) or an RC multiplexer (3), so the hand transmitter always wins; transmitter on and in hand for every computer-driven run | `Car/Tamiya-Baja-King/Control.md` |
| R3 | **Wiring into the transmitter** puts a voltage on a pot wiper outside its range, or shorts its supply | Medium (the transmitter) | Low | Power the DAC from the transmitter's own pot supply; measure each wire before connecting; the first tests with the car's wheels off the ground | `Car/Tamiya-Baja-King/Control.md` |
| R4 | **The on-car computer doesn't see something** (glass, a black surface, anything behind it, a reading missed) and drives into it | Medium (the car, things) | Medium | Throttle capped to a crawl; forward moves look first (30 cm) and stop under 12 cm; short timed steps; a soft bumper; a clear space and the transmitter in hand | `Car/Tamiya-Baja-King/Computer-Control.md` |

## Flying robots (quadcopter, series 3)

| # | Hazard | Severity | Likelihood | Controls | Where |
|---|---|---|---|---|---|
| Q1 | **Propeller cuts** (fingers, eyes) | High | Medium | Propellers OFF for every bench test, probe session and firmware change; prop guards for indoor flight; arm only on the ground, hands clear; eye protection | `Flying/Example-Quadcopter/quadcopter-example.json` |
| Q2 | **It falls out of the air** when its motors are cut | Medium | Medium | The software's stop (ALL OFF, Esc) sends LAND for a flying robot, never motors off; the transmitter's kill switch is the last resort, only when it's low | `Software/Control-Room/`, `Software/Mapping/rnmap/profile.py` |
| Q3 | **A LiPo pack** swells or catches fire | High | Low | Balance charger, charge in a fire-safe bag, never over-discharge (land at the flight-time limit), store at storage voltage | |
| Q4 | **A crash into people or things**, or a fly-away | Medium | Medium | Fly indoors in a cleared room, people behind it; small, light quad (under 250 g) with guards; the explorer keeps its distance and lands when done; a hand on the transmitter | `Software/Mapping/README.md` |

## Sensors and lasers

| # | Hazard | Severity | Likelihood | Controls | Where |
|---|---|---|---|---|---|
| S1 | **Laser eye exposure** (the ESP32 head's LiDAR, the laser-head's rangefinder: simulator fits, in no variant now) | High | Low | Buy only Class 1 laser sensors (LD06 class); never look into the window at close range | `Humanoid/RoboNova1/Mission/Addons.md` |

## The controller and irreplaceable parts

| # | Hazard | Severity | Likelihood | Controls | Where |
|---|---|---|---|---|---|
| C1 | **A failed firmware flash bricks the MR-C3024** | High | Low | Never reflash | `Development/Decisions/0004-no-firmware-reflash.md` |
| C2 | **Wrong voltage or a reversed lead on an add-on's connection** (a USB-serial adapter on ERX/ETX, sensors on AD ports) | High | Low | Measure the pin's voltage before connecting; use matching logic levels (5 V / 3.3 V / RS-232) | the add-on READMEs |

## The project

| # | Hazard | Severity | Likelihood | Controls | Where |
|---|---|---|---|---|---|
| X1 | **Personal details made public** (faces, home, names, emails in files, photos or videos) | Medium | Medium | Filming privacy rules; no personal details in files; review photos before publishing | `Mission/Filming.md`, `CLAUDE.md` |
| X2 | **Someone else's material published without a licence** | Medium | Medium | The three tiers in `THIRD-PARTY.md`; `.gitignore` keeps tier 3 out; check licences before using media | `THIRD-PARTY.md` |
| X3 | **Work lost or broken by a big change** (by a person or an AI assistant) | Medium | Medium | Git commits; delete to the Recycle Bin; `check_all.py`, CI and the pre-commit hook; ask before outward or hard-to-undo actions | `Development/`, `CLAUDE.md` |
| X4 | **A claim that something works on the robot when it was only simulated** | Medium | Medium | The three status words, with dates; a definition of done | `Development/Testing.md` |
