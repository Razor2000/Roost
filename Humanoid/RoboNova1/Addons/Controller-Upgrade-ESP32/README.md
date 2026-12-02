# Controller upgrade: ESP32-S3 + 2× PCA9685 + BNO085

Replacing the 2005 MR-C3024 (ATmega128 at 7.37 MHz, 8-bit, 8 analogue ports, all in use on
your robot) with a modern controller, while **keeping the robot's mechanics and servos**.
The new boards sit on a 3D-printed carrier that bolts to **the same four standoffs** as the
MR-C3024, under the original back cover. Written 2026-11-09.

**Related:** [`..\Per-Limb-Current-Sensing\`](../Per-Limb-Current-Sensing/) adds strain
detection per arm and leg to this upgrade. [`..\RoboNova-MkII-Bus-Servos\`](../RoboNova-MkII-Bus-Servos/)
is the bigger step: new servos that report their own position and current.

**Status: design draft.** Nothing here has been built or tested. The carrier's mounting
dimensions were measured from Hitec's drawing, not the real board. Check them first
("Measure before printing", below).

| | MR-C3024 (now) | This upgrade |
|---|---|---|
| Processor | ATmega128, 8-bit, 7.37 MHz | ESP32-S3, dual-core 32-bit, 240 MHz, 8 MB PSRAM |
| Program memory | 32 KB (spec sheet), roboBASIC only | 8 MB flash (C++ / Arduino, or MicroPython) |
| Servo outputs | 24 | 32 (2 × 16), 24 used |
| Analogue inputs | 8 (all in use) | 7 on the ESP32 plus as many as you add on I2C |
| Balance sensing | Tilt sensor (front/back only), optional gyros | **BNO085 9-axis IMU**: roll, pitch, yaw, falls in any direction |
| Sensor bus | none (I2C bit-banged in roboBASIC) | Hardware I2C: add laser distance sensors, current monitor, foot sensors… |
| Control | IR remote, serial cable | IR remote, **Wi-Fi, Bluetooth**, USB-C |
| Reads servo positions | **Yes (Hitec HMI)** | **No** (standard servo pulses only; see "What you lose") |

## What the manual says about the current mounting

From `Third-Party\Install\CD2\manuals\robonova_robobasic\ROBONOVA-Manual-ENG.pdf`:

| Page | What it says |
|---|---|
| p.7, parts list | 4 × **"Support 3×5 mm"** (M3 standoffs, 5 mm), 4 × **PH/M 3×4** pan-head machine screws, 2 × **PH/T 2×26** tapping screws, 12 × PH/M 2.6×4, a clear **pin cover** for the MR-C3024 |
| p.39, step 9 | "Secure the MR-C3024 to the back body frame with four PH/M 3×4mm bolts." The photo shows four screws, one near each corner. |
| p.42 | Pinout drawing of the board: **seen from behind, servo ports 0–11 down the left side, 12–23 down the right**; top edge: SCL, SDA, PWM, LCD, serial jack, AD0–AD7; bottom: battery connector, power switch (left), charging jack (right) |
| p.48 | Spare servo lead is pushed **under** the board (loosen the four screws, push 3–4 of the longest leads underneath, retighten) |
| p.49, step 11 | "Place the back body cover over the MR-C3024 controller. The back cover snaps into the front cover." Then **two PH/T 2×26 mm screws into the top** of the cover and **two PH/M 2.6×4 mm into the bottom**. The cover has a window for the red power switch and a slot for the charging jack. |

**Not in the manual:** no board dimensions, hole spacing, standoff positions on the frame,
or the inside depth of the back cover. Measured from the p.42 drawing, using the 2.54 mm
header pitch as the scale:
- board about **61 × 50 mm**
- **four holes about 36 mm × 25 mm apart**, symmetric about the board's centre

## The carrier

![Assembly](renders/assembly.png)

Two printed parts, both printable **without supports**:

| Part | File | Print | What it holds |
|---|---|---|---|
| **Deck** | `deck.stl` | flat, bottom down, 3 mm thick | Bolts to the four original standoffs with **4 × M3×6** pan-head screws (the original M3×4 are too short through the 3 mm deck). Carries both PCA9685 boards on 3 mm bosses (**8 × M2.5×6** self-tapping). Windows under the boards save plastic and leave room to push spare servo lead underneath, as before. |
| **Bridge** | `bridge.stl` | **top face down**, fins up | Sits 11 mm above the servo boards on two fins, fixed with **2 × M3×20** screws into nuts trapped under the deck. Carries the XIAO ESP32-S3, BNO085, 5 V regulator and power switch. |

| Seen from behind (as fitted) | From the side | Exploded |
|---|---|---|
| ![From behind](renders/from_behind.png) | ![Side](renders/side.png) | ![Exploded](renders/exploded.png) |

| Deck | Bridge (print side up) | Deck with the MR-C3024 outline |
|---|---|---|
| ![Deck](renders/deck.png) | ![Bridge](renders/bridge_print.png) | ![Compare](renders/compare.png) |

**Layout, as you look at the robot's back:**
- **Two PCA9685 boards side by side**, servo headers on the **outer** edges. The left board
  takes **channels 0–11**, the right board **12–23**, so every servo lead goes to the same side
  it goes to now. Labels on the deck spine and bridge say which is which.
- **The bridge sits between the two rows of servo plugs**:
  - **Power switch** lower-left, where the MR-C3024's switch is, so it lines up with the
    cover's switch window.
  - **XIAO ESP32-S3** lower-right, **USB-C pointing down** to where the charging jack was, so
    the cover's jack slot becomes the programming port.
  - **BNO085** at the top, its axes square to the body.
  - **Regulator** in the middle-left, cable pass-through middle-right.

**Size:** the deck is **61.6 × 65.5 mm**. It's the MR-C3024's width, but 15.5 mm taller,
extending **below** the old board (the top edge lines up with the MR-C3024's). The bridge
top is 21 mm above the standoffs, and the servo plugs reach 27.6 mm. On the MR-C3024 they
reach about 22 mm.

Everything is set at the top of `Carrier.scad` (OpenSCAD) and can be adjusted: hole
spacing, board sizes, gaps, part positions. `part_to_render` selects `assembly`,
`exploded`, `deck`, `bridge` or `compare`.

### Measure before printing

1. **Hole spacing.** Take the MR-C3024 off and measure the four standoffs centre to centre
   (expected about 36 mm across, 25 mm up). Set `mrc_hole_dx` / `mrc_hole_dy`.
2. **Room below the board.** The deck runs 15.5 mm below the MR-C3024's bottom edge. Check
   nothing on the frame is in the way there. If something is, reduce `pca_l` margins, or
   shift the layout up and check the head clearance.
3. **Cover depth.** With the cover on, how far is it from the standoff tops to the inside of
   the cover? It needs to be **at least 28 mm** (servo plugs) and more where the switch
   stands. If it's less, solder **right-angle** servo headers on the PCA9685s (Adafruit's
   boards come with loose headers), or lower `bridge_gap` and `plug_h`.
4. **Switch and jack window positions** in the cover, relative to the board's centre.
   Adjust `sw_x`, `sw_y`, `xiao_x`, `xiao_usb_y` to match.
5. **Your PCA9685 boards' hole spacing.** The defaults are Adafruit #815 (55.9 × 19.05 mm
   holes on a 62.5 × 25.4 mm board). Most clones match, but check.

Measure with the robot **on its back on a towel and the battery unplugged**.

## Hardware

Prices are rough UK guides (2026). The Pi Hut, Pimoroni, Cool Components and Amazon UK
stock most of it.

| Item | About | Notes |
|---|---|---|
| **Seeed XIAO ESP32-S3** | £8–14 | 21 × 17.8 mm, USB-C, Wi-Fi + Bluetooth LE, 11 GPIO. Get the plain one (not "Sense"). |
| **2 × PCA9685 16-channel servo board** | £5–15 each | Adafruit #815 or a clone of the same layout. On the **right-hand** board, bridge the **A0** pad so it answers at **0x41**. |
| **Adafruit BNO085** (#4754) | £20–25 | 9-axis IMU with on-chip sensor fusion. Replaces the tilt sensor and both gyros. |
| **5 V 1 A buck regulator** | £5–10 | e.g. Pololu D24V10F5 (12.7 × 17.8 mm). Feeds the XIAO, LCD, Sharp sensor. |
| **MOSFET power switch module**, 15 A+ | £5–15 | Carries the servo current. The small rocker only switches the module. |
| **Mini rocker switch**, KCD11 type (10 × 15 mm snap-in) | £1 | Red, like the original. Logic current only. |
| **10 A fuse** + inline holder | £3 | In the battery + lead. |
| **TSOP38238 IR receiver** | £2 | 3.3 V-safe replacement for the old receiver. Any spare remote can be learned. |
| Screws | £5 | 4 × M3×6 pan-head, 2 × M3×20 + 2 nuts, 8 × M2.5×6 self-tapping, 4 × M2.5×6 + 4 × M2.5 3 mm standoffs (BNO085) |
| Wire, Dupont/JST leads, 100 k + 47 k resistors, heat-shrink | £5 | |

**Total about £60–110**, depending on genuine vs clone boards.

**Battery:** works with the stock NiMH or the 2S LiFePO4 upgrade
([`..\Battery-LiFePO4\`](../Battery-LiFePO4/)). The MR-C3024's charging jack goes with it,
so **charge off the robot** either way.

## Wiring

### Power

```
Battery + ──[10 A fuse]──[MOSFET switch module]──┬── PCA9685 left  V+ (terminal block)
                                │                ├── PCA9685 right V+ (terminal block)
                    rocker switch (control)      └── 5 V buck regulator ──┬── XIAO 5V pin
Battery − ───────────────────────────────────────── all grounds joined    ├── LCD 5 V
                                                                          └── Sharp IR 5 V
XIAO 3V3 ──┬── PCA9685 VCC (logic, both)       ← NOT the servo supply
           ├── BNO085 VIN, MaxSonar +, light sensor divider, TSOP38238
```

- Servo current goes **straight from the battery to the PCA9685 terminal blocks**, never
  through the XIAO or the thin logic wires. Use 18–20 AWG for the battery and V+ leads.
- **Don't plug in USB while the regulator is powering the XIAO** unless your XIAO's 5 V pin
  is diode-protected. Unplug the battery, or add a Schottky diode in the regulator's output.

### Pin map (XIAO ESP32-S3)

| Pin | Use | Notes |
|---|---|---|
| D0 (A0) | Battery voltage | 100 k (to battery +) / 47 k (to GND) divider: 7.3 V → 2.33 V |
| D1 (A1) | Chest MaxSonar EZ1 (AN) | Power the sonar from **3.3 V** so its output stays under 3.3 V |
| D2 (A2) | Light sensor | CdS + 10 k divider from 3.3 V |
| D3 (A3) | Sharp IR distance (dart launcher) | Powered from 5 V; its output peaks about 3.1 V, which is safe |
| D4 / D5 | **I2C SDA / SCL** | PCA9685 left 0x40, right 0x41, BNO085 0x4A, future sensors |
| D6 | Serial LCD (TX → LCD RX) | 9600 baud, same `0xFE` commands as now |
| D7 | PCA9685 **OE** (both boards) | HIGH = every servo output off: the new "MOTOROFF" |
| D8 (A8) | LED-pair distance sensor | Divide it down first if it's 5 V |
| D9 | IR receiver | |
| D10 | Piezo speaker | |

The old **tilt sensor retires**: the BNO085 does its job better. That leaves one spare
analogue-capable pin (D8 if the LED pair goes too), and I2C is open for more.

### Servo channels

| Robot channel (as in roboBASIC) | Board | Output |
|---|---|---|
| 0–11 (left side seen from behind) | Left, 0x40 | 0–11 (12–15 spare) |
| 12–23 (right side) | Right, 0x41 | 0–11 (12–15 spare) |

Keeping the numbering means the move data converts without remapping.

## Software

The bench sketch is in `firmware\bench_test\bench_test.ino` (Arduino IDE, board "XIAO_ESP32S3",
libraries "Adafruit PWM Servo Driver Library" and "Adafruit BNO08x"). Run it **on the bench
with one servo** and a current-limited supply. It:
1. lists the I2C devices (you should see 0x40, 0x41 and 0x4A)
2. holds every servo output off while it sets up
3. centres the test servo, then sweeps it slowly
4. prints roll/pitch, battery volts and the sensor readings, and shows them on the LCD

### What you lose, and how to live with it

The HSR-8498HB servos speak Hitec's **HMI** protocol, which lets the MR-C3024 read their
positions. With PCA9685 boards they're **ordinary pulse-driven servos**:
- **No `GETMOTORSET`:** the first pulse makes a servo move straight to that position.
  Start-up must therefore begin from a **known pose** (robot sitting or lying down), switch
  the servo groups on one at a time (`OE` plus sending each group's pulses in turn), and
  move slowly.
- **No teaching poses by hand** (moving limbs and reading the positions back).
- **roboBASIC and its move files** don't run on the new board; they're converted (below).

**Getting position reading back:** the HMI read-back is now documented in
[`Servo-Position-Decoding\`](Servo-Position-Decoding/). It's a
50 µs pulse, after which the servo answers with a 550–2450 µs pulse giving its position.
That folder has a bench sketch, and two ways to fit it to the robot:
- keep the PCA9685s, but set them to open-drain output and add multiplexers
- or replace them with a board that has 24+ spare pins

The PCA9685s on their own can only send pulses, so this carrier would change under either
option.

### Converting the moves

roboBASIC moves are lists of positions: `MOVE G6A, 100, 76, 145, 93, 100, 100`. These map
straight to pulse widths. Before converting anything:
1. **Write down your zero-point offsets.** roboBASIC's *Set Zero Point* stores a correction
   for each servo inside the MR-C3024; it won't come across by itself. Copy every channel's
   value from that window.
2. **Calibrate the scale** with one servo: in roboBASIC, move it to 100 and to 145 and mark
   both angles; then do the same with the bench sketch (`posToMicros`). The sketch assumes
   **10 µs per unit (about 1°)** around 1500 µs; correct it if the angles differ.
3. Then the `.bas` files (factory, owner's, 2007 extras) can be turned into data tables
   by a script. The groups (G6A = 0–5, G6B = 6–11, G6C = 12–17, G6D = 18–23), `SPEED`
   and `DELAY` all have direct equivalents. That script is the next job once the bench
   test works.

## Fitting order

1. **Keep the MR-C3024 working first.** Battery, zero points, `Owner-Safe-Start`: you need
   to know which servos are healthy, and you'll want the zero-point values.
2. Build and test on the bench (sketch above), one servo, then all 24 on the bench.
3. Note the zero points, unplug the battery, remove the back cover (2 screws top, 2
   bottom) and the MR-C3024 (4 screws). **Keep the four standoffs.** Bag the board and
   screws: it's your way back.
4. Fit the deck (4 × M3×6), the PCA9685s, the bridge. Plug the servos into the same-numbered
   outputs (0–11 left, 12–23 right).
5. First power-up with the robot **lying on its back on a towel**, `OE` held high, then
   switch groups on one at a time.

## Not confirmed

- **Hole spacing and board size** are measured from a drawing (±1 mm or so).
- **Free space below the board** and **the cover's inside depth**: not in the manual.
- **10 µs per unit** for converting positions: an assumption to check with a servo.
- How the HSR-8498HB behaves with **no pulse**. It's expected to go limp, like with
  `MOTOROFF`; check on the bench.
- The **LCD on 3.3 V logic**: SparkFun serial LCDs usually accept a 3.3 V TX signal, but
  check yours. If not, use a single-transistor or level-shifter buffer.
