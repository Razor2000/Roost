# Driving the Baja King from a computer

**Status: investigation (2026-11-16), nothing built or tested.** How the project's software
(the Control Room, `../../Software/Control-Room/`) could drive a standard hobby RC car, starting with
**a programmatic interface into its own RC transmitter**, and the other routes to compare it
with.

## What the car listens to

A hobby RC car's receiver sends each servo (and the speed controller) a **pulse 50 times a
second**: about 1.0 ms is full one way, 1.5 ms centre (neutral), 2.0 ms full the other way. The
transmitter turns the position of its wheel and trigger into those numbers and sends them over
the radio. So there are three places a computer can step in:

```
 the computer ──(1)──> transmitter ──radio──> receiver ──(3)──> steering servo
                       (wheel, trigger)        │               speed controller ──> motor
                 (2) another transmitter ──────┘
```

1. **Into the transmitter:** make the transmitter think its wheel and trigger moved.
2. **Another transmitter** the computer can talk to directly, bound to a receiver in the car.
3. **On the car:** a small computer on board makes the pulses itself.

## This car's radio: RadioLink RC4GS V3 and R6F

From RadioLink's manual and retailers' listings (not yet checked on the set itself):

- **RC4GS V3 transmitter:** 2.4 GHz pistol grip, **5 channels**: 1 steering, 2 throttle, 3-5
  auxiliary (switches and knobs). It has a **fail-safe (F/S) menu**, so the receiver can be told
  what to do when the signal is lost: set **throttle to neutral** (hazard R1).
- **Its DSC socket is an output**, for a simulator, FPV head-tracking (channels 5 and 6) or a
  TBS Crossfire module. **I found no trainer (student) input in its manual**, so route 1a isn't
  open as far as the manual says. (One forum post calls the DSC socket a trainer port; that's
  unconfirmed. A test with a scope or an ESP32 reading it would settle it.)
- **Its USB socket** only updates the firmware: it's not a PC link.
- **R6F receiver:** 6 channels, PWM out (one listing also says SBUS; another only PWM), about
  400 m on the ground. **No gyro** (that's the R6FG). Channels 1 and 2 drive the steering servo
  and the TBLE-02S; **channels 3-6 are spare**, so a switch on the transmitter (channel 3) can
  choose hand or computer driving in route 3.

So for this car: **route 1b** (into the wheel and trigger) is the way into its own transmitter,
and **route 3** (an ESP32 on the car, the transmitter's channel 3 switch choosing who drives) is
the way to mapping. Before 1b, open the transmitter and check with a multimeter that the wheel
and trigger are potentiometers (a voltage that changes smoothly on the middle wire), not
hall-effect sensors or a digital encoder; a hall sensor's output wire can usually be replaced by
a DAC the same way, but measure it first.

## Route 1: into the standard transmitter (what was asked)

The car and its receiver stay exactly as they are; only the transmitter is touched.

### 1a. The trainer (buddy) port, if it has one

Some transmitters have a socket for a second "student" transmitter: it takes a **PPM** signal
(every channel's pulse one after another on one wire). An Arduino or ESP32 can make that signal,
and the transmitter sends it as if the student were driving. Flipping the trainer switch hands
control back.

- **Good:** no opening anything; the transmitter's own range, fail-safe and switch to take over.
- **But:** most **pistol-grip car transmitters have no trainer port** (they're common on stick
  transmitters for planes, and on some higher-end car radios). This car's RC4GS V3 doesn't
  appear to take a trainer input (above).

### 1b. Replacing the wheel and trigger potentiometers' signal

Inside the transmitter, the wheel and the trigger each turn a **potentiometer**: three wires,
the transmitter's supply (often 3.3 V), ground, and the **wiper**, whose voltage *is* the
position. Cut (or unplug) each wiper wire and feed it a voltage from the computer instead:

- **A DAC** (digital-to-analogue converter): two **MCP4725** boards (one per channel, I2C) or a
  dual **MCP4922**, powered from the **transmitter's own pot supply**, so the voltage can never
  go outside what the pot gives. A microcontroller (an **ESP32**, which also has Bluetooth for
  the Control Room) sets them.
- **Or a digital potentiometer** (e.g. MCP41xxx) wired in place of each pot, with the same
  resistance; same idea, a little more fiddly about its voltage limits.
- **A hand/computer switch** (a small double-pole switch, or the microcontroller's own relay)
  puts the real pots' wipers back, so the transmitter works by hand again.

Calibrate once: read the wiper voltage with a multimeter at full left, centre, full right, and
full throttle, neutral, full brake/reverse; the microcontroller maps its commands to that range.

- **Good:** works with **any** transmitter, no trainer port needed; the car isn't touched; the
  transmitter still does the radio and its own fail-safe; no new radio to buy or bind.
- **But:** the transmitter has to be opened and soldered (its warranty, if any, is gone); each
  transmitter is wired differently; **nothing comes back from the car**, so for mapping its
  sensors need their own link (or a camera watching it, `../../Software/Control-Room/Robot-Camera/`); and if
  the microcontroller hangs holding a voltage, the car keeps going (so a watchdog, below).
  A transmitter that reads its wheel with a digital encoder rather than a pot needs route 1a, 2
  or 3 instead: check with a multimeter first.

### 1c. Moving the wheel and trigger with servos

Two servos mounted on the transmitter turn the wheel and pull the trigger. Crude and slower,
but nothing is opened and it's fully reversible. Only worth it if the transmitter mustn't be
opened at all.

## Route 2: a transmitter the computer can talk to

A modern open radio system takes commands from a computer directly:

- **ExpressLRS (ELRS):** a small ELRS transmitter module takes the **CRSF** serial protocol, which
  an ESP32 (or a USB-serial adapter from the PC) can send; an ELRS **PWM receiver** in the car
  drives the servo and speed controller. Telemetry comes back (the battery voltage, the link).
- **An EdgeTX radio** (OpenTX's successor): plugged into the PC by USB it acts as a joystick, and
  it takes a trainer signal in; handy as the hand transmitter that can always take over.
- **One EdgeTX radio for both, in place of the RC4GS V3:** a **RadioMaster MT12** (pistol grip,
  ELRS) with the Control Room on its USB port, a Lua script on the radio turning each letter into
  one step, and a switch choosing hand or computer in its mixes. Proposed in
  [0044](Proposals/0044-one-transmitter-for-hand-and-computer.md) (Discussing; whether its USB port
  offers the Lua mode is still to check).

- **Good:** clean, documented protocols; a real fail-safe; long range; the car keeps a normal
  receiver and the human can always drive it.
- **But:** new radio parts to buy (a module and a receiver, roughly the price of a cheap hobby
  radio), and the stock transmitter isn't used. Check the radio rules for the country before
  changing power or bands (ELRS 2.4 GHz is licence-free in most places at its default power).

## Route 3: a computer on the car

**Designed in detail, with its sketch: [`Computer-Control.md`](Computer-Control.md).**

An ESP32 (or a Raspberry Pi with a servo board) on the car makes the steering and throttle pulses
itself, and the car's sensors (distance sensors, a compass, wheel encoders) connect to it. This
is how most small self-driving car projects work (e.g. Donkey Car).

- **An RC multiplexer** (a small board, e.g. Pololu's RC multiplexer) between the receiver, the
  ESP32 and the servo/speed controller: a third transmitter channel, or simply the receiver's
  signal, chooses hand or computer, so **the transmitter can always take over**.
- It speaks the same protocol as the RoboNova's mapping program (one letter per move in, a
  reading and "D" out; `../../Software/Mapping/README.md`), over Bluetooth serial, so the Control
  Room drives and maps with it unchanged, like the example car profile does in simulation.

- **Good:** the best route for **mapping**: sensors, moves and replies all on the car, measured
  in the car's own frame; no transmitter opened.
- **But:** the most to build (a mount, power from the car's battery through a regulator, wiring
  to the multiplexer); it needs a 2-channel receiver that keeps working as the override.

## Speed controller

**This car has an ESC: a Tamiya TBLE-02S (item 45057)** in place of the kit's mechanical
speed controller, on the R6F receiver's channel 2. What that means for computer control, from the retailers' and Tamiya's listings
(not yet checked against its manual):

- **It reads the ordinary servo pulse** (1-2 ms, 50 times a second) on the throttle channel, so
  every route above drives it unchanged, with **smooth throttle from a crawl** (good for
  measured indoor steps).
- **Forward, brake and reverse**, reverse at up to 50 % of forward, and reverse **can be turned
  off**. Many car ESCs only go into reverse after brake, back to neutral, then reverse again;
  its manual will say whether this one does. If so, the ESP32's "back" move must send that
  sequence, and it's worth timing on the stand.
- **It learns its neutral and end points from the transmitter** (its set-up procedure). In
  routes 1 and 2 the same transmitter still sends them, so nothing changes. In route 3 the
  ESP32 makes the pulses itself: it must use the same 1.0/1.5/2.0 ms range, or the ESC is set up
  again with the ESP32 as the "transmitter".
- **Its BEC gives the receiver and steering servo 6 V at 1.5 A**, and a servo that draws more
  can make it cut out. An ESP32 and sensors on the car get **their own 5 V regulator** from the
  battery, not the BEC. The ESP32's 3.3 V pulses drive servo and ESC inputs in most cases
  (check on the stand; a small level shifter if not).
- **Battery 6.6-7.2 V**: a 6-cell NiMH (7.2 V) or a 2-cell LiFePO4 (6.6 V, like the RoboNova's
  add-on); Tamiya **doesn't recommend LiPo** with it.
- **Motor:** the stock RS-540 (brushed), or a sensored Tamiya brushless motor; brushed motors
  over 25 turns.

## Compared

| | 1a trainer port | 1b into the pots | 1c servos on the transmitter | 2 ELRS / EdgeTX | 3 computer on the car |
|---|---|---|---|---|---|
| Needs | A trainer port | Opening the transmitter, 2 DACs, an ESP32 | 2 servos, a mount | ELRS module and receiver | ESP32, multiplexer, mount, sensors |
| Car changed? | No | No | No | Receiver swapped | Board added |
| Hand takeover | Trainer switch | Hand/computer switch | Take the transmitter | The radio | Multiplexer |
| Readings back from the car | No | No | No | Some (telemetry) | **Yes, all** |
| Maps with the Control Room | Only with a camera or separate sensor link | Same | Same | Same, plus telemetry | **Yes, as it is** |
| Effort | Least | Small | Small, crude | Medium | Most |

## Recommendation

For this car (RC4GS V3, R6F, TBLE-02S):

1. **Into its own transmitter: 1b.** The RC4GS V3 shows no trainer input, so a DAC goes into the
   wheel's and the trigger's signal wire (powered from the transmitter's own sensor supply), with
   a hand/computer switch and a watchdog. It proves computer control with the car untouched.
   First measure the two sensors (pots or hall sensors) and their voltages at the ends and
   centre. (If a test shows the DSC socket does take a trainer signal after all, **1a** is
   simpler.)
2. **For mapping: route 3.** An ESP32 on the car speaking the mapping protocol, with an RC
   multiplexer switched by the **RC4GS V3's channel 3** (spare on the R6F), so the transmitter
   can always take over. Mapping needs the car's own readings, and the TBLE-02S is already the
   right kind of ESC. This is where it should end up; 1b can be skipped if computer control
   through the transmitter isn't wanted for its own sake.
3. **If a new transmitter is wanted:** one radio for hand and computer, in place of 1b
   ([0044](Proposals/0044-one-transmitter-for-hand-and-computer.md), Discussing).

Either way, the computer side is one small ESP32 sketch: one command letter in, steering and
throttle set for that move's time, then **neutral**, then "D" back, so a single press moves the
car one measured step (the way the RoboNova's moves work; `"time_s"` in its profile).

## Safety (Development/Hazard-Log.md, R1-R4)

- **A watchdog to neutral:** if the ESP32 hears nothing for about half a second, it sets
  steering centre and throttle neutral (and in 1b, puts the hand switch back if it can).
- **One step per command**, never "keep driving", so a PC or link that stops leaves the car
  stopped (the same rule as the RoboNova's mapping program, hazard M6).
- **The fail-safe set to neutral throttle** (the RC4GS V3's F/S menu, for the R6F), for when the
  transmitter's signal is lost; test it by switching the transmitter off with the wheels up.
- **Wheels off the ground** for the first runs; the lowest speed (ESC training mode); a large
  clear space; the hand transmitter switched on and in hand.
- **Batteries:** 6-cell NiMH or 2-cell LiFePO4 only (the TBLE-02S takes 6.6-7.2 V; no LiPo),
  charged by the same rules as the others (P1-P2).

## Sources

Tamiya's description of the kit (TL-01B chassis, RS-540, 3-step speed controller);
[RC Scrapyard: Baja King](https://rcscrapyard.net/tamiya-baja-king.htm) (kit 58301, 2002, the
TL-01B); [Instructables: Arduino controls a cheap RC car transmitter](https://instructables.com/Arduino-controls-cheap-RC-car-transmitter)
(driving a transmitter's inputs from an Arduino). The ELRS CRSF protocol and EdgeTX are
documented on their own sites (expresslrs.org, edgetx.org). The ESC:
[Tamiya USA: TBLE-02S](https://www.tamiyausa.com/shop/electronics/rc-esc-tble-02s-brushless) (no LiPo),
[RC Car Shop: 45057](https://rccarshop.co.uk/ta45057-tamiya-electronic-speed-control-tble-02s-p),
[PB Tech: 45057](https://www.pbtech.com/product/RCTTMA45057/Tamiya---RC-ESC-TBLE-02-Brushless)
(60 A, 6.6-7.2 V, BEC 6 V 1.5 A, reverse 50 %, motors over 25 turns). The radio:
[RC4GS V3 manual (ManualsLib)](https://www.manualslib.com/manual/2922956/Radiolink-Rc4gs-V3.html)
(5 channels, DSC output, F/S menu, USB for firmware, R6F compatible);
[RobotShop: R6F](https://www.robotshop.com/products/radiolink-r6f-6ch-receiver) (6-channel PWM,
400 m); [IntoFPV forum](https://intofpv.com/printthread.php?tid=14105) (the unconfirmed
"DSC is a trainer port").
