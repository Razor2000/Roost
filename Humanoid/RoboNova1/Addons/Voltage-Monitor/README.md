# Voltage monitor (battery voltage on AD6)

Two resistors from the battery into **AD6** let the robot read its own battery voltage. This is
the circuit on the **last page of the ROBONOVA-I manual** (v1.00, p.48, "Low voltage
schematic"). Every program here already reads it:
- `robot_voltage`, the low-battery warning (blinks port 52, shows "Low Voltage");
- self-test step 1 and the fuel gauge in `Owner-Safe-Start` (`../../Software/roboBasic/README.md`);
- the `V` reading the Control Room uses to warn and stop at a low battery (hazard P8,
  `../../../../Development/Hazard-Log.md`).

**On your robot: not fitted.** AD6 is empty (checked 2026-11-24), so until this is built those
programs read a floating port.

## How it works

The AD ports read 0-5 V as 0-255. Two equal resistors halve the battery voltage, so a battery up
to 10 V fits, and the programs work out volts as **10 × reading ÷ 256** (one volt = 25.6):

| Battery | At AD6 | Reading |
|---|---|---|
| 7.5 V (fresh NiMH) | 3.75 V | 192 (`BATT_MAX`) |
| 6.2 V (2S LiFePO4 warning) | 3.1 V | 159 |
| 5.8 V (NiMH warning) | 2.9 V | 148 (`BATT_MIN`) |

## Parts

| Part | Qty | Notes |
|---|---|---|
| **50 kΩ resistor**, ¼ W | 2 | The manual's value. 50 kΩ isn't a standard value: use **47 kΩ** (common) or 51 kΩ. The pair must match; any equal pair from about 4.7 kΩ to 50 kΩ works. Draws about 0.07 mA. |
| **100 nF ceramic capacitor** | 1 | Not in the manual, but fit it: at 50 kΩ the AD input is fed through about 25 kΩ, more than the chip's analogue input prefers, so readings come out low or jumpy without it. It also smooths servo dips, so one dip doesn't set off the warning. |
| 3-pin servo-style lead, or Dupont leads | 1-2 | One end on a servo channel, one on AD6 |
| Heat-shrink | | Over every joint |

## Wiring

The manual's schematic (p.48, "3. Low voltage schematic"):

```
VCC
 │
 R1  50k
 │
 ├────────── AD7   ← the manual's label; its own code reads AD(6): use AD6
 │
 R2  50k
 │
 ⏚  0 (ground)
```

As built here, the same circuit with the supply named and one part added:

```
servo channel V pin (battery +)
 │
 R1  50k (or 47k)
 │
 ├─────────────────┬────────── AD6 S (signal)
 │                 │
 R2  50k (or 47k)  C  100 nF   ← not in the manual; see Parts
 │                 │
servo channel G pin (battery −) ─── AD6 G (ground)
```

- **"VCC" in the manual means the battery**, not the controller's 5 V: a divider across a
  fixed 5 V would always read 2.5 V, and the code's 10 × reading ÷ 256 only gives volts if
  the top is the battery.
- **AD6, not AD7:** the schematic says AD7 but the code beside it reads `AD(6)`, and so do
  all the programs here. On your robot AD7 is the IR remote.

## What the lead looks like

A drawing of the likely build (an estimate, not to scale, not yet built): one lead, with the
parts soldered in the middle under heat-shrink.

![The voltage monitor lead](lead.svg)

To make it:
1. **Cut two 3-pin servo-style leads** (a cheap servo extension cut in half gives both ends).
2. **Servo-channel end:** keep red (V, battery +) and black/brown (G). Cut the signal wire
   back and tape it off.
3. **AD6 end:** keep signal (white/orange) and ground. Cut its red (V) wire back and tape it
   off, so it can't touch the battery side.
4. **Solder R1** in line on the red wire. Its far end is the junction.
5. **Solder R2 and the capacitor** ("104" = 100 nF; either way round) from the junction to
   ground.
6. **Join the junction to the AD6 signal wire**, and the two grounds to each other.
7. **Heat-shrink** each joint, then a clear sleeve over the lot (about 3-4 cm).
8. **Meter it before plugging in:**
   - nothing plugged in: servo plug V to G reads about 94 kΩ (both resistors);
   - servo end plugged in only: AD6 plug S to G reads about half the battery voltage.
9. Plug the servo end in the same way round as a servo (ground towards the board's G mark),
   and the AD6 end the same way on the AD header.

- **Battery + from a free servo channel's V pin.** That pin carries the battery voltage after
  the power switch, so the divider doesn't drain the pack while the robot is off. **Measure it
  first:** V to G with a multimeter should read the battery voltage (about 6-7.5 V). The
  Bluetooth module already takes its power from a servo channel (`../Bluetooth/`).
- **Leave the AD6 V pin unconnected.** It supplies 5 V for sensors and doesn't carry the battery voltage.
- **Never put the battery straight onto AD6 S.** More than 5 V on an AD pin can damage the
  controller; that's what the divider is for.
- Work with the battery unplugged, and check with the meter before power-up that S to G reads
  nothing like a short.

## Check it

1. Switch on with `Owner-Safe-Start` loaded and turn on the sensor display (◀ on the 2nd row);
   it ends on AD6 and shows volts.
2. Measure the battery with a multimeter at the same time, robot standing still.
3. If they differ by more than about 0.1 V (resistor tolerance, the controller's 5 V reference),
   shift `BATT_MIN`, `BATT_MAX` and the table in `batt_pct`.

For a 2S LiFePO4 pack, set `BattType = 1` (warning at 6.2 V), as in `../Battery-LiFePO4/`.
