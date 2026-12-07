# Part A: strip back to stock, then build it up again

The series starts from a **genuine stock RoboNova-1**, so every later improvement can be
shown against it. This robot has its 2009 add-ons fitted (`../Docs/Previous-Owner-Robot.md`),
so the first job is to take them off, carefully enough that each one can go back.

Written 2026-11-14; brought up to date 2026-12-07 (proposal 0113). Film or photograph each step
([`Filming.md`](../../../Mission/Filming.md), episode 1).

## What "stock" means here

| Stock RoboNova-1 | This robot now (its **Current** variant) |
|---|---|
| 16 HSR-8498HB servos (legs ch 0-4, 18-22; arms ch 6-8, 12-14) | the same, plus the grips' servos (ch 9, 15) |
| MR-C3024 controller | the same, **firmware 2.7** (keep it: don't reflash) |
| Fixed hand brackets (HR1B-0011) on both forearms | A **Hitec grip on each hand** (ch 9, 15) since 2026-11-29, when the **dart launcher** (ch 15 aim, ch 16 trigger) came off |
| IR remote and its receiver | the receiver on AD7, as stock (it may have been moved to the top of the head) |
| NiMH pack and charger | the same, plus the new bench and LiFePO4 harness (`../Addons/Battery-LiFePO4/`) |
| No sensors, no LCD, no Bluetooth | chest sonar, tilt sensor, light sensor, home-made IR pair, the LCD (held off the robot), Bluetooth module; the Sharp IR came off with the dart launcher |

**Check first:** are the two stock hand brackets still in the box? If not, print stand-ins
to the stock size (`../Addons/Gripper-Hands/README.md`, "Building your own"). The arms
should weigh and balance about the same as stock for the baseline to be fair.

## Before you take anything off

1. **Photograph the whole robot**, front, back and both sides, and the controller's header
   bank straight on. That photo answers the open questions about which lead goes to which
   port (`../Docs/Previous-Owner-Robot.md`).
2. **Run the probe once** (Control's Probe part in the Control Room, with `Get-It-Working.bas` over the
   Bluetooth module) with everything still fitted, and save the findings: a record of every channel and AD port as they were.
3. Have ready: small zip bags, a marker, masking tape for lead labels, and a tray for screws
   (they're tiny, and the grips' screws differ from the brackets').

## Taking it off, in order

| # | Remove | Notes | Label the lead with |
|---|---|---|---|
| 1 | **Dart launcher** (right hand) with its trigger servo (Futaba S3115) and the Sharp IR sensor riding on it | **Done 2026-11-29.** **Its ch 15 servo is an HSR-8498HB: keep it with the dart launcher** | "ch 15 dart launcher aim", "ch 16 trigger", "Sharp → AD?" |
| 2 | **Both grips** (Hitec #138080) | Unplug ch 9 and ch 15; fit the stock hand brackets. Each grip's screws go back into its own bag | "ch 9 grip L", "ch 15 grip R" |
| 3 | **LCD** | Unplug its 3-wire lead from the header beside the serial jack | "LCD port" |
| 4 | **Chest sonar** (MaxSonar EZ1) | From the chest plate | "AD3 sonar" |
| 5 | **Light sensor** and the **home-made IR LED pair** on the shoulder strip | | "AD2 light", "AD1?" |
| 6 | **Tilt sensor** (#136062), glued inside the back cover | Only if it comes off cleanly; otherwise unplug it and leave it (it weighs a few grams) | "AD0 tilt" |
| 7 | **Bluetooth module** inside the chest | Unplug from ERX/ETX. Its pairing with the gamepad is stored in the module, so it survives | "ERX/ETX BT" |
| 8 | **IR receiver**: move it back to its stock place if it was relocated | The remote must still work: it's the stock robot's only input | |

Put the stock program on: `../Programs/current/Owner-Safe-Start.bas`'s self-test will
complain that sensors are missing (key 0 carries on anyway); `Calibration.bas` and
`Mapping-Robot.bas` work with `HAS_TILT = 0`.

## The stock baseline (film all of it)

1. `../Getting-Started.md`: charge, power up, zero points.
2. **The calibration routine** (`Calibration.md`), filmed with the camera page tracking the
   robot: real step lengths, real turn angles, on your floor.
3. **The stock course runs:** walk 1 m, turn 90°, course A and B from a script. Expect it to
   wander and its turns to be off: that's the point of the baseline.

## Building it back up

Each step gets its own short video: fitted, tested, and what it changed.

| Order | Add | Variant (now) | Why here | Software |
|---|---|---|---|---|
| 1 | **Grips** (left grip back; right: a grip or the stock hand) | Current | Hands for the arm experiments (`Arms.md`), and they change the arms' weight before the walking is tuned | probe page: find ch 9 limits |
| 2 | **LCD in a 3D-printed case** | Current (held off the robot) | Shows the robot's state (stage, battery, last command) on camera, without a PC | the backpack: `../3D-Models/LCD-Backpack/` (designed, removable: it rules out lying on the back, so off for runs where it may fall); `LCDINIT` / `PRINT` |
| 3 | **Tilt sensor** | Current | Fall detection and get-up | `HAS_TILT = 1` |
| 4 | **Front distance sensor** (chest sonar, or the Sharp IR) | Current (the sonar) | Stop before obstacles | `SENSOR`, `DIST_PORT` |
| 5 | **Bluetooth module** | Current | The PC/phone link for mapping | `run_robot.py` |
| 6 | **LiFePO4 pack + SwivelHips** | none yet (a big change) | Steady power and real turns | `HAS_YAW = 1` |
| 7 | **Head pan servo + heading sensor** (and two gyros) | gyros-head | Scanning and heading: the big mapping gain | `HAS_PAN = 1` |
| 7a | **Two low IR sensors** | none yet | The head looks over low obstacles (Course 1's 10-20 cm blocks); two short-range Sharps low down, ±25° (`../Addons/Low-Sensors/`) | `HAS_LOW = 1` |
| 8 | **ESP32 sensor head** (IMU, ToF or LiDAR), and a **low 8-zone ToF** | none yet (a big change: a controller) | Then the **ROS 2 bridge** (`Mapping.md`); the low ToF nearly stops the bumps on Course 1 | |
| — | The dart launcher | none now; optional (stage 16, Launches things) | Fun, but wide and one-sided; leave it for the end | `DartFitted = 1` |

The light sensor and the home-made IR pair come back only if a variant needs them.

## Open questions this answers

- Which AD port each sensor really used (the header photo and the labels).
- How much the add-ons' weight changed the walking (the Stock baseline against Current).
- Whether the stock hand brackets are still around, or need printing.
