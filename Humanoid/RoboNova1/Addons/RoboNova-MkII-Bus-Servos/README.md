# RoboNova Mk II: smart bus servos

A modern rebuild of the RoboNova-1 around **serial bus servos** that report their own
**position, speed, load, current, voltage and temperature**. The robot can then feel when a
joint pushes against something, be posed by hand, start up without snapping, and go soft
when it falls. It keeps the RoboNova's layout, proportions and channel numbering, so the old
moves can be carried across. Written 2026-11-09.

**Status: concept and starter design.** Nothing is built. The printed brackets are a first
set based on the STS3215's published outside size; **check them against Feetech's STEP
model before printing** (see "Brackets").

If you want to keep the original servos, the smaller step is the ESP32 controller upgrade
([`..\Controller-Upgrade-ESP32\`](../Controller-Upgrade-ESP32/)) plus per-limb current
sensing ([`..\Per-Limb-Current-Sensing\`](../Per-Limb-Current-Sensing/)).

## The servo: Feetech STS3215 (12 V version recommended)

| | HSR-8498HB (RoboNova-1) | STS3215, 7.4 V | **STS3215, 12 V (recommended)** |
|---|---|---|---|
| Size | about 40 × 20 × 37 mm | 45.2 × 24.7 × 35 mm | same |
| Weight | 55 g | about 55 g | about 55 g |
| Torque | 7.4 kg·cm at 6 V | about 19 kg·cm (2.5×) | **about 30 kg·cm** (4×) |
| Supply | 6–7.4 V | 6–7.4 V | about 4–14 V |
| Battery | NiMH / 2S LiFePO4 | 2S LiFePO4 | **3S LiFePO4** |
| Position sensing | Potentiometer; readable via Hitec HMI on the MR-C3024 only | **12-bit magnetic encoder**, 4,096 steps per turn |
| Reports | Position | **Position, speed, load, current, voltage, temperature** |
| Wiring | One lead per servo to the controller | **Daisy-chained** on a 3-wire bus, two sockets per servo |
| Gears | Karbonite (plastic) | Metal |
| Price | discontinued | £15–20 |

It's popular (the open-source SO-100/101 robot arms use it), so there's plenty of code,
spare parts and help around.

### Why 12 V (changed 2026-11-10)

The STS3215 comes in two voltages with the same body. **For the Mk II, use the 12 V
version** (e.g. ST3215 **C047**, "12 V 30 kg") with a **3S LiFePO4** pack (9.0–10.95 V,
9.9 V nominal):
- **About half the current** for the same work (power = volts × amps). That means smaller
  voltage dips, cooler connectors and thinner wiring. With 20 servos, peaks drop from
  roughly 15–25 A to roughly 8–15 A.
- **About 50% more torque** than the 7.4 V version: margin for hip-yaw joints, the dart launcher and
  carrying things.
- **Same chemistry, same charger:** the Imax B6 Mini from the battery add-on charges 3S LiFe
  too.

**What to check:** every part on the servo supply must be rated for **at least 12 V**: the
bus adapter, the hub, the 5 V regulator for the electronics, the fuse and the MOSFET switch.
That's normal for these parts, but read each data sheet. **Don't mix the two servo
versions** on one bus.

**If you'd rather stay at 7.4 V** (e.g. part C001, rated 6–7.4 V), a **2S LiFePO4** fits it
and the RoboNova-1's battery carries over. Never use a 2S LiPo (8.4 V full) with the 7.4 V
version.

## Joints and IDs

Bus servos are addressed by **ID**. Using **ID = RoboNova channel + 1** keeps every move file
convertible (ID 0 is avoided because it's easy to confuse with "no ID"):

| Limb | RoboNova channels | Bus IDs | Bus chain |
|---|---|---|---|
| Left leg (ankle roll, ankle, knee, hip pitch, hip roll) | 0–4 | 1–5 | Chain 1 |
| Left arm (shoulder, upper arm, elbow) + left grip | 6–8, 9 | 7–10 | Chain 2 |
| Right arm + dart-dart launcher aim | 12–14, 15 | 13–16 | Chain 3 |
| Right leg | 18–22 | 19–23 | Chain 4 |
| **Optional:** waist turn (5), head pan (10), head tilt (11) | 5, 10, 11 | 6, 11, 12 | Chain 2 |

Four short chains, one per limb, spread the current and keep a fault in one limb from
stopping the others. The dart launcher's trigger can stay a small ordinary servo on an ESP32 pin.

## Electronics

| Item | About | Notes |
|---|---|---|
| **20 × Feetech STS3215, 12 V** (16 + grip, dart launcher aim, waist, head) | £300–450 | Buy one first and check its size against the brackets |
| **Seeed XIAO ESP32-S3** | £8–14 | Same brain as the ESP32 upgrade |
| **Bus-servo adapter** (Waveshare "Bus Servo Adapter (A)", or Feetech URT-1) | £5–15 | UART to the servos' half-duplex bus, with power terminals |
| **4-way bus hub** | £5 | Or a small printed board with four 3-pin outputs: one chain per limb |
| **Adafruit BNO085** IMU | £20–25 | Balance and fall detection |
| **INA226** with 0.01 Ω shunt | £5 | Total current and battery voltage. Per-servo current now comes from the servos themselves. |
| **3S LiFePO4** (9.9 V), 2,000–3,000 mAh, 20 A+ | £35–60 | e.g. Wheelspin lists Spektrum 3S LiFe packs (2,200 and 3,200 mAh). Check the C rating gives 20 A or more. |
| 20 A main fuse, MOSFET power switch, 7.5–10 A fuse per chain, 5 V buck regulator (12 V-rated input) | £20 | |
| 470–1,000 µF 25 V low-ESR capacitor per chain | £4 | At the hub, one per chain |
| Reused from the RoboNova-1 | | Serial LCD, MaxSonar, Sharp sensor, light sensor, IR receiver, piezo, dart launcher |

**Electronics total about £400–500** including the servos, plus printing filament and screws.

**Power layout:**

```
3S LiFePO4 ──[20 A fuse]──[MOSFET switch]──┬──[7.5–10 A fuse]──┬ 1,000 µF ── chain 1 (left leg)
   (XT60, 16 AWG)                          ├──[7.5–10 A fuse]──┬ 1,000 µF ── chain 2 (left arm, head, waist)
                                           ├──[7.5–10 A fuse]──┬ 1,000 µF ── chain 3 (right arm, dart launcher)
                                           ├──[7.5–10 A fuse]──┬ 1,000 µF ── chain 4 (right leg)
                                           └── 5 V buck regulator ── ESP32, IMU, sensors, LCD
                                               (a Raspberry Pi 5 needs its own 5 V 5 A regulator)
```

- Each STS3215 can draw about 2–2.7 A when stalled. Use 18 AWG from the hub to each chain,
  and keep chains to 5 servos at most, because the bus cable carries the whole chain's
  current through every servo's connectors.
- The INA226 sits after the main fuse to measure the total current and battery voltage: a
  true **fuel gauge** by counting charge used.
- **Bench testing:** the bench supply and watt meter setup in the battery add-on works
  here too: set the supply to 10 V for a 3S LiFePO4 system.

## Brackets

![Two servos joined by a clamp and U-bracket](renders/joint.png)

`MkII-Brackets.scad` (OpenSCAD) holds a starter set. STLs are exported alongside:

| Part | File | Used for |
|---|---|---|
| **Clamp** | `clamp.stl` | Holds a servo body; its back face bolts to the next part (4 × M3, 16 mm square) |
| **U-bracket** | `ubrkt.stl` | Goes on a servo's horn and rear idler; its web bolts to the next clamp. Used at the knees, elbows and shoulders |
| **Cross** | `cross.stl` | Two bolt faces at 90°: where two joints meet at one point (hips and ankles: pitch + roll) |
| **Foot** | `foot.stl` | Plain sole plate with a seat for the ankle-roll servo's clamp. **Superseded by the sensing foot below**, but handy for a first test leg. |

![Bracket set](renders/set.png)

**How a leg goes together** (same layout as the RoboNova-1, from the foot up): foot →
ankle-roll servo in a clamp → cross → ankle-pitch servo → U-bracket (shin) → knee servo in a
clamp → U-bracket (thigh) → hip-pitch servo → cross → hip-roll servo, clamped to the pelvis
plate.

**Before printing:**
1. **Get the STS3215 STEP file** (Feetech or Waveshare publish it) and correct the values in
   the `[STS3215 (check against the STEP file)]` section: horn screw circle, idler size,
   shaft position, body screw holes. **These aren't confirmed yet.**
2. Print one clamp and one U-bracket and test-fit them on a real servo before printing a set.

**Print settings:** PETG, ABS/ASA or nylon (PA-CF for the legs if you can), 4 walls, 40%+
infill, clamps and U-brackets flat on their largest face. Brackets take real load in a
walking robot: PLA tends to creep and crack.

**Still to design:** pelvis and chest plates, shoulder brackets, the hands/grip, a head
mount, the controller carrier (much simpler than the PCA9685 one: an ESP32, an adapter, a
hub and an IMU), and shells.

**Size:** the STS3215 is about 5 mm longer and wider than the HSR-8498HB, so with the same
layout the Mk II comes out roughly **15–20% bigger**: about 345–360 mm tall against the
RoboNova-1's roughly 300 mm (12 in). That's a rough estimate; the bracket design settles it. The original
shells won't fit; they'd be reprinted at the new size.

## Sensing feet (for uneven ground)

![Sensing foot, exploded](renders/foot_exploded.png)

`MkII-Foot.scad` replaces the plain `foot.stl` with a foot that **feels where the weight is**.
Four force sensors per foot give:
- **contact:** exactly when each foot lands (or doesn't, over a dip)
- **centre of pressure:** where on the foot the weight sits, front/back and side to side.
  If it reaches the edge of the foot, the robot is about to tip.
- **weight split** between the two feet

This is the standard balance signal on research humanoids, and far more direct than servo
current or the IMU alone. Together with soft soles and contact-triggered stepping, it's what
lets the Mk II cope with carpet, rug edges, small bumps and gentle slopes. Expect it to
handle "mildly uneven", not grass or gravel.

**How it works:** three printed layers.

| Part | File | Print | Does |
|---|---|---|---|
| **Top plate** | `foot_top.stl` | upside down (flat face on the bed) | The ankle-roll clamp bolts on top (16 mm M3 square). Four 0.6 mm pockets underneath hold the sensors, with channels taking their tails out to the side edges. The ADS1115 board sits on the toe, held by a zip-tie. |
| **Sole plate** | `foot_sole.stl` | flat | Four 10 mm **pucks** press up on the sensors' active areas, so all the weight on that foot passes through them. Held by 4 × M3 screws through **loose** holes in the top plate (tighten, then back off a quarter turn): the sole must **float**, or the screws carry the weight instead of the sensors. |
| **Tread** | `foot_tread.stl` | flat, **TPU 95A** | Soft, grooved sole: grip, and it settles over small bumps. Glue it on with contact adhesive. |

![Section through the foot](renders/foot_section.png)

**Parts per robot** (two feet):

| Item | Qty | About | Notes |
|---|---|---|---|
| **FSR** (Interlink FSR 402, or a similar 18 mm round thin-film sensor) | 8 | £3–8 each | Pocket size is set for the FSR 402: measure yours and adjust `fsr_d` |
| **ADS1115** 16-bit ADC board | 2 | £3–8 each | One per foot. Left at **0x48** (ADDR to GND), right at **0x49** (ADDR to VDD) |
| 10 kΩ resistors | 8 | | One pull-down per sensor |
| 4-core flexible cable | 2 × 30 cm | | I2C + power up each leg. Use silicone wire: it flexes at every step. |
| M3 × 8 self-tapping screws | 8 | | Sole retaining |

**Wiring:** each FSR goes from 3.3 V to an ADS1115 input, with 10 kΩ from that input to
ground. The inputs are A0 toe-left, A1 toe-right, A2 heel-left, A3 heel-right. Both ADS1115s
share the I2C bus with the IMU (0x4A) and the INA226 (0x44): no new ESP32 pins are needed.

**Test sketch:** `firmware\foot_pressure_test\foot_pressure_test.ino` (library "Adafruit
ADS1X15"). It reads all eight sensors about 100 times a second and prints, per foot:
- the load
- the centre of pressure in mm
- whether the foot is on the ground

It also shows the left/right weight split and each foot's front/back CoP on the LCD.

**Calibrating:** FSRs are uneven and not linear. Stand the robot (or press each sensor) with
known weights, such as kitchen-scale readings, and set `CAL_L` / `CAL_R` so each sensor reads
in grams. Then set `CONTACT` just above the reading of a foot held in the air.

**Using it while walking** (the next software steps):
1. **Contact-triggered stepping:** lower the swing foot until it reads contact, instead of to
   a fixed height. That copes with bumps and dips.
2. **Ankle balance:** tilt the ankle to keep the CoP near the foot's centre while standing
   and in double support.
3. **Weight-shift check:** only lift a foot once the split shows the weight has moved onto
   the other one.

## Software

`firmware\bus_servo_test\bus_servo_test.ino` (XIAO ESP32-S3, library "SCServo" from Feetech
or Waveshare). Over USB serial:
- **`s`:** scan the bus, listing every servo with position, load, current, voltage and
  temperature
- **`t`:** **teach mode**: torque off; move the limbs by hand and their positions print. This
  is how new poses get recorded.
- **`h`:** hold: torque on **at the current positions**, so nothing jumps
- **`c`:** **collision demo**: sweeps one joint slowly; if its current stays above 700 mA
  for 100 ms, it stops and goes limp, and reports where it was blocked

**Carrying the RoboNova-1 moves across:** a roboBASIC position (10–190, 100 = centre, about
1° per unit) becomes `2048 + (pos − 100) × 11.4` steps (0.088° per step), with a per-joint
direction flip and zero offset. `SPEED` maps to the servo's own speed setting. A converter
script for the `.bas` files is a later step, once a leg is built and the scale is checked.

**What the feedback enables, in rough order of difficulty:**
1. **Safe start-up:** read every position, switch torque on where each servo already is.
2. **Teach by hand:** record poses with torque off.
3. **Stop when blocked:** per-joint current limits during each move.
4. **Fall handling:** the IMU sees the fall; relax the joints just before impact, then get up.
5. **Compliance:** lower holding torque so the robot gives when pushed.
6. **Balance:** IMU-driven ankle and hip corrections while walking.
7. **Health:** log each servo's temperature and current over time to spot wear.

## Other upgrades a modern small humanoid would have

Roughly in order of value for effort:

| Upgrade | What it adds | How, cheaply |
|---|---|---|
| **Walking engine with inverse kinematics** | Walking generated from targets (step length, turn, step height, foot position), so you can walk in any direction, adjust on the fly and use the foot sensors, instead of replaying fixed poses | Software only: leg inverse kinematics plus a gait generator on the ESP32-S3 |
| **Wireless gamepad** | Proper analogue control: walk speed, direction, turn | A Bluetooth gamepad (PS4/PS5, Xbox, 8BitDo) through the Bluepad32 library on the ESP32 |
| **Phone and web control, telemetry, over-the-air updates** | Live readings (servo temperatures, currents, battery, CoP) on a phone or PC; new firmware without plugging in | Built into the ESP32: Wi-Fi web page and OTA updates |
| **Expressive face** | Eyes and expressions instead of a character LCD | A round 1.28" colour display (GC9A01) and/or RGB LED eyes (WS2812) |
| **Real sound** | Speech, sound effects, music instead of piezo beeps | I2S amplifier (MAX98357A) + a small speaker |
| **Camera and microphone** | Face and colour tracking, markers (AprilTags), voice commands | **XIAO ESP32-S3 Sense**: same board plus a camera, mic and microSD for about £5 more. For real vision, add a Raspberry Pi Zero 2 W or Pi 5. |
| **More joints** | Waist turn, head pan/tilt, wrists. Modern humanoids usually have 20–30. | More STS3215s on the existing chains (the IDs are reserved above) |
| **Protective falling** | Detect the fall (IMU), go soft, put the arms out, get up automatically | Software, plus padded shells |
| **Battery management** | Accurate fuel gauge, automatic sit-down before the battery runs flat | The INA226 (already listed) counting charge used |
| **Simulation "digital twin"** | Test walks safely in a simulator first, and later train a learned walking controller | Export the robot as a URDF/MuJoCo model; this project's OpenSCAD models are a start |
| **ROS 2** | Plug into the wider robotics software world: mapping, navigation, visualisation | micro-ROS on the ESP32, or ROS 2 on a Raspberry Pi |

**Already covered elsewhere in this folder:** bus servos with feedback, IMU, foot pressure
sensing, per-joint current limits, teach-by-hand.

## Roadmap

1. **Buy 2 servos + the adapter**: run the test sketch, check the size against the brackets,
   correct the SCAD values.
2. **Build one leg** (5 servos) on a bench stand, with a **sensing foot**; check the
   proportions, test the foot sensors and port one walking step.
3. Build the second leg and the pelvis; stand and balance with the IMU.
4. Arms, chest, controller mount, head.
5. Shells, and porting the full move set.

## Not confirmed

- The STS3215's horn hole circle, idler size, shaft offset and body screw positions: the
  brackets use placeholders.
- The current units (6.5 mA per step is Feetech's STS register unit). Check with a meter.
- Final size and weight of the Mk II: estimates until the brackets are done.
- The sensing foot's FSR pocket size (set for the Interlink FSR 402) and how well the
  floating sole works in practice: test one foot on a kitchen scale first.

## Sources

- [STS3215 specs (servodatabase)](https://servodatabase.com/servo/feetech/sts3215)
- [STS3215 C001 7.4 V (Babsco)](https://shop.babsco.com/feetech-sts3215-19-5kg-smart-servo-c001)
- [ST3215-C047 12 V 30 kg datasheet (Seeed, via Kamami)](https://download.kamami.pl/p1203183-17bcda86-6ebc-4dc5-b704-7e06e8de6af9.pdf)
- [STS3215 specs and feedback (aifitlab)](https://aifitlab.com/products/feetech-sts3215-servo-motor)
- [STS3215 manual (manuals.plus)](https://manuals.plus/ae/1005009214017320)
- [STS3215 Python and Waveshare driver tutorial (GitHub)](https://github.com/commanderfun/STS3215)
- [STS3215 setup guide (Hackster)](https://www.hackster.io/ian-hong/feetech-serial-bus-servo-sts3215-setup-guide-fd16aa)
