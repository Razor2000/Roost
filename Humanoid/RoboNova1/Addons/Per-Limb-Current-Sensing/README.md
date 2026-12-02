# Per-limb current sensing

An add-on to the ESP32 controller upgrade ([`..\Controller-Upgrade-ESP32\`](../Controller-Upgrade-ESP32/)):
measure how much current **each arm and each leg** draws, so the robot can tell when a limb
is **pushing against something**, carrying a load, or has a servo starting to fail. The
original HSR-8498HB servos stay. Written 2026-11-09.

**Status: design draft**, not built or tested.

## Why per limb, not per servo

The PCA9685 boards feed every servo from one shared supply rail, so the only way to measure
each servo separately would be 16+ sensors and a custom power board. One sensor per limb
gets most of the benefit for four small boards:

| You can tell | You can't tell |
|---|---|
| **Which limb** is straining, blocked or overloaded | Which joint in that limb |
| A limb drawing more than usual while standing still (a servo fighting itself or binding) | Small differences between servos |
| How much each limb's supply voltage sags | |

Combined with the BNO085 and knowing which move is running, "left leg, during step 3" is
usually enough to react sensibly.

## The four limbs

Channel numbers are the MR-C3024's (kept by the ESP32 upgrade):

| Limb | Channels | Sensor address | Expected current (rough) |
|---|---|---|---|
| **Left arm** + left grip | 6, 7, 8, 9 | INA226 **0x44** | 0.2–0.5 A holding, up to 2–4 A moving or blocked |
| **Right arm** + dart launcher | 12, 13, 14, 15, 16 | INA226 **0x45** | as above |
| **Left leg** | 0, 1, 2, 3, 4 | INA226 **0x46** | 0.5–1.5 A standing, up to 4–7 A walking or blocked |
| **Right leg** | 18, 19, 20, 21, 22 | INA226 **0x47** | as above |
| Spares (5, 10, 11, 17, 23) | | not sensed | fed from the PCA9685 rail as normal |

The ranges are guesses from the HSR-8498HB's figures (stall 1.2 A at 6 V, 1.48 A at 7.4 V).
**Measure your own** with the test sketch: these are what the thresholds get set from.

Addresses 0x44–0x47 avoid the PCA9685 boards (0x40, 0x41) and the BNO085 (0x4A).

## Hardware

| Item | Qty | About | Notes |
|---|---|---|---|
| **INA226 current/voltage sensor board** (e.g. CJMCU-226) | 4 | £3–6 each | I2C. Most come with a **0.1 Ω shunt**, which only reads up to 0.8 A. **Swap it for a 0.01 Ω (R010) 2512 resistor**, giving up to 8.2 A, or buy boards sold with an R010 shunt. |
| 0.01 Ω 2512 shunt resistors, 2 W+ | 4 | £2 | Only if the boards have 0.1 Ω |
| **Servo extension leads**, 10–15 cm | 18 | £5 | One per sensed servo, made into "power-split" leads (below) |
| 18 AWG silicone wire (red/black) | 2 m | £3 | Limb power buses |
| Small screw-terminal or solder bus per limb | 4 | £3 | Joins the limb's red wires |
| Foam tape | | | |

**About £25–40** in total.

## Wiring

Each sensor sits in the **+ supply** to one limb (high-side), after the main fuse and power
switch:

```
                        ┌─[INA226 0x44]── left-arm bus  ──► red wires of ch 6, 7, 8, 9
Fused, switched ────────┼─[INA226 0x45]── right-arm bus ──► red wires of ch 12–16
battery +               ├─[INA226 0x46]── left-leg bus  ──► red wires of ch 0–4
                        ├─[INA226 0x47]── right-leg bus ──► red wires of ch 18–22
                        └──────────────── PCA9685 V+ terminals (spare channels only)

INA226 VCC = XIAO 3V3, GND = common ground, SDA/SCL = the same I2C bus (D4/D5)
```

**The "power-split" leads** (reversible: the servos aren't modified):
1. Take a short servo extension lead and **cut its red wire** in the middle.
2. **Servo end:** the red wire goes to that limb's bus.
3. **Controller end:** fold the red wire back and heat-shrink it, so that servo gets **no
   power from the PCA9685's V+ pin**.
4. Signal and ground still run straight through to the PCA9685 header.

Label each lead with its channel. Keep **ground common** everywhere: the servo's black
wire still reaches ground through the PCA9685 header, and the battery − must also connect to
the PCA9685 boards' GND terminals.

**Address pins** (A1, A0) on each INA226: 0x44 = VS, GND · 0x45 = VS, VS · 0x46 = VS, SDA ·
0x47 = VS, SCL. Many boards use solder pads; check yours.

**Where they go:** the four boards are about 20 × 17 mm each. Fix them on foam tape in the
lower torso (below the controller carrier, or in the battery bay), with the limb buses as
short as possible. Nothing needs printing.

## Software

`firmware\limb_current_test\limb_current_test.ino` (XIAO ESP32-S3, no extra libraries):
- reads all four INA226s about 50 times a second and prints current and voltage per limb
- **strain detection demo:** if a limb stays above its threshold for 150 ms, it:
  1. switches that limb's servo outputs off (they go limp)
  2. shows `Left arm blocked` on the LCD and beeps
  3. after 2 seconds, gently restores the limb's last positions

**How to set thresholds:**
1. Run the sketch with the robot standing still: note each limb's holding current.
2. Run normal moves (walk, bow, wave) and note each limb's peaks.
3. Set each threshold about 30–50% above the normal peak for that limb.

For a smarter version, keep a separate threshold **per move**: walking legitimately loads
the legs far more than bowing does.

**Uses:**
- **Stop when blocked:** an arm meeting the table or a leg kicking a wall.
- **Gentle handling:** detect someone holding a limb and relax it.
- **Health check:** a limb drawing noticeably more current at rest than it used to suggests
  a servo going bad, or a joint binding.
- **Battery:** per-limb voltage shows sag under load. If it collapses while walking, the
  battery is the limit.

## Not confirmed

- Real current figures for your robot: the ranges above are estimates.
- INA226 board layouts vary (shunt size, address pads). Check yours before soldering.
- How the HSR-8498HB behaves with its signal removed (expected to go limp, as with
  `MOTOROFF`).
