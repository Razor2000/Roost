# The Baja King with a computer on board (route 3)

**Status: designed and written 2026-11-16; nothing bought, built, compiled or run.** The sketch
(`Programs/stock/car_driver/car_driver.ino`) has **not been compiled** (there's no Arduino toolchain on
this PC). `test_car_driver.py` checks, on the PC, that its letters and move directions match the
profile, that the safety pieces are there, and that the lines it sends map. Why this route:
[`Control.md`](Control.md).

An ESP32 rides on the car. It speaks **the same protocol as the RoboNova's mapping program**
(one letter in; "M", the readings, "D" out), so the Control Room connects to it over Bluetooth,
drives it from Control's Drive part, and maps with it, with no change to the app. The transmitter
keeps the last word: its **channel 3 switch** chooses who drives, through an **RC multiplexer**
that doesn't depend on the ESP32 working.

```
                    RC4GS V3 (in your hand)
                          │ 2.4 GHz
                    R6F receiver ── ch3 ──┬──────────────> multiplexer SELECT
                     ch1 │  ch2 │         └─(level shift)─> ESP32 GPIO34 (who drives?)
                         ▼      ▼
                  multiplexer HAND inputs 1, 2
   ESP32 GPIO25 ──> multiplexer COMPUTER input 1     multiplexer out 1 ──> steering servo
   ESP32 GPIO26 ──> multiplexer COMPUTER input 2     multiplexer out 2 ──> TBLE-02S ESC ──> motor
   ESP32 I2C (21 SDA, 22 SCL) ──> VL53L5CX (front, 8 zones)  +  BNO085 (heading)
   ESP32 GPIO35 <── battery through 100k / 47k
   Bluetooth "BajaKing" <──> the Control Room (Web Serial), or USB for the bench
```

## Parts

**The full list, with quantities and rough prices: [`Parts.md`](Parts.md).** In short: an
original ESP32 board (Classic Bluetooth), a Pololu 4-channel RC servo multiplexer, a VL53L5CX
ToF sensor, a BNO085 IMU, a 5 V buck regulator, a level shifter or resistor for channel 3, the
battery divider, a fuse and switch, and leads.

**The multiplexer** (Pololu 2806, FAILMODE jumper off) passes the receiver unless channel 3's
pulses are above about 1700 µs, and goes back to the receiver if channel 3's signal is lost. It
**doesn't watch the ESP32's signals**: if the ESP32 goes silent while channel 3 says computer,
the steering servo and the ESC get no pulses at all, so the ESC must stop when its signal stops
(checked in the first power-up, step 2), and flipping channel 3 to hand gives control back.
The sketch only counts itself in charge above 1800 µs, so it never thinks it drives while the
multiplexer gives the car to the receiver. Set channel 3's end points to 100 % (about 1000 and
2000 µs) on the RC4GS V3.

## Wiring

![The on-car wiring: R6F and ESP32 into the multiplexer, its outputs to the steering servo and the TBLE-02S; the sensors on I2C; the ESP32's own 5 V from the battery](wiring.svg)

[`wiring.svg`](wiring.svg) (designed, not built). In words:

1. **Receiver to multiplexer:** R6F ch1 → multiplexer hand input 1; ch2 → hand input 2; ch3 →
   the multiplexer's select input, and (Y-lead, through the level shifter) → ESP32 GPIO34.
2. **ESP32 to multiplexer:** GPIO25 → computer input 1 (steering), GPIO26 → computer input 2
   (throttle). Signal only: their + wires are not connected (the servo rail is the ESC's BEC).
3. **Multiplexer to the car:** output 1 → steering servo, output 2 → the TBLE-02S's signal lead.
   The multiplexer is powered from the servo rail.
4. **Grounds joined:** the ESP32's GND to the servo rail's ground (one wire), so the pulses
   have a common reference.
5. **I2C:** VL53L5CX and BNO085 on 3.3 V, SDA 21, SCL 22.
6. **Power:** battery → fuse → switch → 5 V regulator → the ESP32's 5 V pin.

## Why an original ESP32 (Classic Bluetooth)

The Control Room talks to a robot through Chrome's **Web Serial** API (`navigator.serial`,
`../../Software/Control-Room/js/link.js`): it opens a **serial port**. A Bluetooth device shows up as
a serial port only if it offers the **Serial Port Profile (SPP, over RFCOMM)**, which is part of
**Classic Bluetooth**: Windows makes a COM port for it when it's paired, and Chrome lists it (on
a PC, and on Android since 2025). The RoboNova's Bluetooth module works this way.

**Bluetooth LE has no standard serial profile.** BLE "UART" boards use a maker's own service
(e.g. the Nordic UART Service), which a web page reaches through a different API, **Web
Bluetooth**, and the Control Room doesn't have that link. The ESP32-S3 and C3 only have
Bluetooth LE; the original ESP32 has both, so with it the car works with the app unchanged.

To use an S3 or C3 instead, the Control Room would need a new link beside *Bluetooth or USB
serial* and the demo robot: **Web Bluetooth** (the Nordic UART Service), or **Wi-Fi** (a
WebSocket to the ESP32). Both are possible; neither is built.

## The sketch

`Programs/stock/car_driver/car_driver.ino`, in the Arduino IDE (esp32 by Espressif 3.x, board **ESP32
Dev Module**; libraries **ESP32Servo**, **Adafruit BNO08x**, **SparkFun VL53L5CX**).

| Letter | Move (the profile's) | What the car does |
|---|---|---|
| `F` / `B` | forward / reverse | Straight, at the capped throttle, for the move's time, then neutral |
| `L` / `R` | forward_left / forward_right | Full lock, forward |
| `Z` / `C` | reverse_left / reverse_right | Full lock, reverse |
| `P` | stop | Stays put, reports |
| `G` | scan | Reports without moving |
| `?` | header | `S ray 0 5 400` (the tof8 kit); its heading counts from here |
| `X` | ALL OFF | Neutral at once, no reply |

After a move: `M <letter>`, `B` if it was blocked, `H <heading>`, eight `R <angle> <cm>`
(−1 = nothing in range), `V <raw>` (volts × 25.6), `D`. In **hand mode** it moves nothing and
answers `I hand control...` then `D`.

- **Forward moves look first:** refused (`B`) if anything in the middle four zones is under
  `STOP_CM` (30 cm), and cut short if something comes within `EMERGENCY_CM` (12 cm). Reverse
  moves can't see behind (a rear sensor is a later addition).
- **Reverse:** if `REVERSE_NEEDS_BRAKE_FIRST`, it brakes, goes to neutral, then reverses (check
  the TBLE-02S's manual, and time it on the stand).
- **Heading:** the mapper reads `H` as the heading in the arena's frame, so set
  `START_HEADING_DEG` to the arena's start heading (arena E 0°, Course 1 90°). (A later protocol
  change could send it from the app instead.)
- **The watchdog** restarts the ESP32 if it stops for 2 s; while it restarts it sends no pulses,
  and the steering servo and the ESC get no pulses until channel 3 goes back to hand (Parts, above).

## First power-up (on the stand, wheels off the ground)

1. **Transmitter first:** set the RC4GS V3's **fail-safe** (F/S) to throttle neutral; switch the
   transmitter off and check the wheels stop.
2. **Multiplexer alone**, ESP32 not powered: channel 3 to computer. Nothing reaches the servo
   or the ESC now, so **the wheels must stay still** (the TBLE-02S stopping with no signal); if
   they don't, stop here. Back to hand: the transmitter drives again. Then switch the
   transmitter off: the multiplexer and the R6F's fail-safe must both leave it stopped.
3. **ESP32 on USB**, car battery in, channel 3 on hand: open the Arduino serial monitor (115200)
   and check the start line says `IMU ok, ToF ok`. Type `?`, then `G`: the `S` line, then the
   readings and `D`. Hold a hand in front: the middle zones read it; on the left, the left zones
   (`+` angles) do, or set `ZONES_MIRRORED`.
4. **Channel 3 to computer**, type `F`: the wheels turn the forward way for 0.6 s, then stop. If
   backwards, set `THROTTLE_REVERSED`; if the steering is the wrong way on `L`, `STEER_REVERSED`.
   Then `B`, and check reverse works (the brake-first setting).
5. **Hand over mid-move:** send `F` and flip channel 3 to hand at once: the wheels stop, and the
   transmitter drives.
6. **Bluetooth:** pair "BajaKing" with the PC, then in the Control Room choose the Baja King once
   its profile maps (below), *Bluetooth or USB serial*, *Connect*.

## Calibration (on the floor)

At the capped throttle, measure what each letter really does, the way the RoboNova's are
measured (`../../Humanoid/RoboNova1/Mission/Calibration.md`): 10 presses of `F` along a tape (`dx`, and
its spread `sx`), 10 of `L` and `R` with a protractor and tape (`dx`, `dy`, `dth`), the same in
reverse. Put the averages and spreads in `baja-king.json`, **remove `"maps": false`**, and the
car is in the Control Room's Map tab and the experiments like every robot that maps.

## Safety

Hazard log `R1`-`R4` (`../../Development/Hazard-Log.md`). In short: one step per letter then
neutral; the throttle cap; the watchdog; the multiplexer and channel 3 so a person can always
take over; the transmitter's fail-safe; first runs on the stand; then a large clear space, a
cushion or bumper on the front, people behind it.
