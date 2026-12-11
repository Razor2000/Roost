# Tamiya Baja King: a 1/10 off-road truck

**New here?** This is one of [Roost](../../README.md)'s robots. [Open it on the hosted copy](https://razor2000.github.io/Roost/Software/Control-Room/#robot/Car/Tamiya-Baja-King) (nothing to install) to see its variants, stages and moves and drive its simulation; where it has got to is in the [robot table](../../README.md#the-robots); how robots, variants, add-ons and stages fit together, and how to work on it with the real robot, is in [the guide](../../Product/Guide.md).

**Status: designed, not built.** How a computer could drive it is compared in
[`Control.md`](Control.md); the chosen route, an ESP32 on the car that the transmitter can
always overrule, is designed in [`Computer-Control.md`](Computer-Control.md), with its sketch
(not compiled or run yet). It's in the Control Room's robot picker
(*Tamiya Baja King (car)*): Probe draws a car for it, but it isn't mapped or simulated
until it can take commands and its moves are measured (its profile says `"maps": false`).

| What | Where | In the repository? |
|---|---|---|
| This README, `robot.json` (the front door: where each of its files is, `"paths"`; each one's job and writer: [`../../Software/robots.py`](../../Software/robots.py)), its profile `baja-king.json` | here | Yes |
| Its body drawing: its steering servo (channel 0), drive motor (channel 1) and wheels, made from the example car's and scaled to its size, every length a guess until measured (Decision 0057) | [`body.json`](body.json) | Yes |
| How a computer could drive it through its RC transmitter (or around it) | [`Control.md`](Control.md) | Yes |
| The on-car ESP32: parts, wiring, first power-up, calibration | [`Computer-Control.md`](Computer-Control.md), its wiring diagram [`wiring.svg`](wiring.svg) | Yes |
| What to buy: every part in the wiring diagram, with rough prices | [`Parts.md`](Parts.md) | Yes |
| What's next for it, in order (build it, then put it on the computer) | [`Proposals/`](Proposals/README.md) | Yes |
| Its sketch, and the firmware record the Program tab shows | `Programs/stock/car_driver/car_driver.ino`, `firmware.json` | Yes |
| The PC test of the sketch against the profile and the mapper | `test_car_driver.py` (run by `check_all.py`) | Yes |

## The car

Tamiya kit **58301**, released 2002: a 1/10 electric off-road truck on the **TL-01B** chassis
(the TL-01 touring car with longer arms and dampers), so **shaft-driven 4WD**, an **RS-540**
motor, and a **3-step mechanical speed controller** in the kit. Steering is a standard servo.

**This car (as the maintainer has it, 2026-11-16):**
- **ESC: Tamiya TBLE-02S** (45057), fitted in place of the mechanical speed controller: forward,
  brake and reverse, 6.6-7.2 V (NiMH or LiFePO4, **not LiPo**), a 6 V 1.5 A BEC
  (`Control.md`, Speed controller).
- **Radio: RadioLink RC4GS V3** transmitter (2.4 GHz, 5 channels) and **R6F** receiver
  (6 channels, PWM): channel 1 steering, channel 2 throttle, 3-6 spare. Its manual shows no
  trainer input (the DSC socket is an output) and its USB socket is for firmware only, so the way
  into the transmitter is wiring into its wheel and trigger (`Control.md`, This car's radio).

**Still to note:** the steering servo, the battery and its plug, and whether everything still
works.

## Safety

It's much bigger, heavier and faster than the other robots here, and runs on its own once a
computer drives it. First runs **wheels off the ground** (on a stand), then outdoors or in a
large clear space at the lowest speed, with the hand transmitter able to take over and a
**fail-safe to neutral** if the computer or link stops (`Control.md`, Safety;
`../../Development/Hazard-Log.md`, R1-R4).
