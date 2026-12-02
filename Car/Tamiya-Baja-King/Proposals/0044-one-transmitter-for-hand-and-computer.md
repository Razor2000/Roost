# 0044: One transmitter for hand and computer (a RadioMaster MT12)

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-11-20 |
| **Robots** | Car/Tamiya-Baja-King |
| **Area** | Drive and map (`../../../Product/Features.md`), this robot's folder |
| **Issue** | (none yet) |

Research only: nothing bought, built or tested. The routes it's compared with are in
[`../Control.md`](../Control.md).

## The problem

The Baja King's RC4GS V3 can't be driven by a computer without opening it: it has no trainer
input and its USB socket only updates its firmware (`../Control.md`, This car's radio). So today
the computer either wires a DAC into its wheel and trigger (route 1b) or rides on the car with a
multiplexer and a second set of leads (route 3). The maintainer asked for **a new transmitter
that does both**: driven by hand, and driven by the Control Room, one switch choosing which.

## The idea

Replace the RC4GS V3 and the R6F with a **RadioMaster MT12** (pistol grip, **EdgeTX** firmware)
in its **ExpressLRS (ELRS)** version, and the small ELRS PWM receiver it comes with (about
£90-110 with the receiver). The R6F speaks RadioLink's own protocol, so it can't stay.

```
Control Room ──USB-C cable (Web Serial)──> MT12 ──ELRS 2.4 GHz──> ELRS receiver in the car
                                            │                       ch1 ──> steering servo
                      a Lua script reads     │                       ch2 ──> TBLE-02S
                      the move letters       │
                      switch SA: hand / computer
```

1. **The PC talks to the transmitter.** EdgeTX can give a serial port to a Lua script on the
   radio (`serialRead`, `serialWrite`). On the MT12's USB port that's a USB serial device, so
   Windows makes a COM port and the Control Room's *Bluetooth or USB serial* link opens it
   unchanged.
2. **A Lua script on the radio** (`baja.lua`, in the car's folder, copied to the radio's SD card)
   speaks the mapping protocol's letters (`F`, `B`, `L`, `R`, `Z`, `C`, `P`, `X`, `?`): for each,
   steering and throttle for the move's time from `baja-king.json`, then neutral, then `D`.
   One step per letter, as now.
3. **Switch SA chooses who drives,** in the radio's own mixes:
   - line 1: the wheel and trigger, active with SA on **hand**;
   - line 2: steering centre and **throttle neutral**, active with SA on **computer**;
   - line 3: the script's values, **Replace**, active with SA on computer.

   If the script stops, EdgeTX turns off the mixer line using it, so line 2's neutral is what's
   left. Flipping SA to hand takes over at once, with the wheel already in hand.
4. **Readings come back:** the radio gets ELRS telemetry (link quality; the battery's voltage if
   the receiver measures it), which the script can send as a `V` line.
5. **The car** gets the new receiver on the TBLE-02S's and steering servo's leads, and the ESC is
   set up again (its neutral and end points) with the MT12.

Mapping still needs the car's own readings (distance, heading): route 3's ESP32 and sensors
(`../Computer-Control.md`). With the MT12 as the hand transmitter there, its multiplexer's
select channel comes from the new receiver's channel 3 instead of the R6F's.

## Why it's worth it

- Computer control **with nothing opened or soldered** (route 1b's DAC wiring and hazard R3 go).
- The hand takeover is **in the same radio, on one switch**, not a second box.
- Some readings come back, which route 1b never gives.
- The Control Room drives it from Direct control as it is; the stage it helps is the car's
  first computer-driven moves (`../stage-notes.json`).

## What it would change

- **Shared or the robot's?** All the robot's: the Lua script, the radio's model set-up, and the
  docs in this folder. No change to `Software/`: the link and protocol are the ones in use.
- `README.md` and `robot.json` (the radio and receiver), `Control.md` (the radio section and the
  recommendation), `Parts.md` (the MT12 and receiver), `Computer-Control.md` (the multiplexer's
  select channel from the new receiver).
- **Safety** (`../../../Development/Hazard-Log.md`): R1 gains *the script stops* (line 2's
  neutral) and *the PC stops* (one step per letter); R2's takeover becomes switch SA; R3 doesn't
  apply. The ELRS receiver's fail-safe set to no pulses or neutral, tested by switching the radio
  off with the wheels up.
- **Licences:** EdgeTX is GPL v2; a Lua script written here is the project's own. Nothing
  copied in.

## How we'd know it works

- **PC-tested:** a test, like `test_car_driver.py`, that the script's letters and directions
  match the profile.
- **Robot-tested**, on the stand, wheels off the ground: SA on hand, the wheel drives; SA on
  computer, `F` from the Control Room's serial console moves the wheels 0.6 s and stops;
  stopping the script leaves throttle neutral; unplugging the USB cable mid-move ends the step at
  neutral; switching the radio off stops the wheels (the fail-safe).

## Other ways

- **Keep the RC4GS V3 and wire into it** (route 1b): no new radio, but the transmitter is opened.
- **An ELRS module the computer drives, beside the RC4GS V3** (route 2): no Lua, but two radios
  and a multiplexer on the car for the takeover.
- **A RadioLink radio with a trainer port**, keeping the R6F: RadioLink's trainer system lists
  only receivers with PPM output, and the R6F isn't one; not confirmed to work.
- **A stick radio (RadioMaster TX16S):** the same EdgeTX idea and a confirmed trainer input,
  but a stick radio is awkward for driving a car by hand.

## Open questions

- **Does the MT12 offer the Lua mode on its USB port?** The EdgeTX docs confirm a Lua mode for
  serial ports and that the MT12 is the one black-and-white radio whose firmware has mixer
  scripts; no example was found of a PC feeding its channels over USB. If not, its AUX serial port
  does, through a USB-serial adapter (3.3 V, about £5). Check on the radio, or in its manual,
  before buying.
- **How fast is the script?** How often EdgeTX runs it, and how closely it can time a 0.6 s step:
  to be measured.
- **Which receiver:** the bundled one (the ER3C-i in some bundles) has few channels; channel 3
  for route 3's multiplexer needs one with at least three PWM outputs.
- **ELRS or the 4-in-1 version?** ELRS for telemetry and range; the 4-in-1 suits other makers'
  receivers. ELRS is assumed here.
- Does the TBLE-02S set up with the MT12 the same way (its manual)?

## Discussion

- 2026-11-20, the maintainer: asked for a new transmitter that can be driven by hand and by the
  computer. Claude: researched and wrote this; Discussing until the maintainer decides.

## Sources

[MT12 product page](https://radiomasterrc.com/collections/all/products/mt12-surface-radio-controller),
[MT12 manual V1.1](https://cdn.shopify.com/s/files/1/0609/8324/7079/files/MT12_Manual_English_V1.1.pdf)
(SBUS trainer, USB modes, the Lua serial option);
[EdgeTX: serialRead](https://luadoc.edgetx.org/lua-api-reference/serial-ports/serialread),
[serialWrite](https://luadoc.edgetx.org/lua-api-reference/serial-ports/serialwrite),
[mixes scripts](https://luadoc.edgetx.org/v/next-snapshot/overview/script-types/mixes-scripts)
(the MT12 the one black-and-white target; a stopped script disables its mixer line),
[data exchange with the model setup](https://luadoc.edgetx.org/2.10/part_ii_-_opentx_lua_api_programming_guide/data-exchange-with-the-edgetx-model-setup);
[RadioLink trainer system](https://manuals.plus/asin/B089K4DJRG) (PPM receivers only).
