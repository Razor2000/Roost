# Servo position decoding (Hitec HMI)

Reading the **HSR-8498HB servos' positions** without the MR-C3024, so a new controller
(the ESP32 upgrade, or anything else) keeps the things position feedback gives:
- **safe start-up:** read where every joint is, then switch on there, like `GETMOTORSET`
- **teaching poses by hand:** move the limbs, record the positions
- **checking moves:** commanded vs actual position, to see a joint that's blocked or
  sagging

Written 2026-11-10. **Status: protocol documented, bench sketch written, not yet tested on a
servo.**

Main source: **i-Bot (Richard Ibbotson), "Hitec HSR-8498HB Digital Servo Operation and
Interface", rev 0.5, January 2007**, a copy of which is in
`..\..\..\Third-Party\Docs\HSR-8498HB-Servo-iBot.pdf`. It's based on Hitec's notes and on measuring a real
servo.

## Inside the servo

- **Processor:** an ATmega8 at 4 MHz, powered at 3.1 V.
- **Position sensor:** a 4.7 kΩ potentiometer on the output shaft, read by its 10-bit ADC.
- **Range:** end stops at just over 190°.
- **Signal line:** **bidirectional and open-collector**. It needs an **external pull-up**,
  which the MR-C3024 provides.
- **No true current sensing.** Any "current" the servo reports is probably calculated.

## The three modes (chosen by the width of the pulse the controller sends)

| Pulse sent | Mode | Use |
|---|---|---|
| **550–2450 µs** | **Standard pulse**: an ordinary servo | Moving. 1500 µs = centre. **Angle = (pulse − 1500) / 10 degrees**, so 900–2100 µs ≈ ±60° and 550–2450 µs ≈ ±95°. |
| **50 µs** | **Extended pulse: position feedback** | **Reading the position**: what the RoboNova uses |
| 100 / 150 / 200 µs | Extended pulse: parameter sets 1 / 2 / 3 | Said to change gain and dead band; i-Bot saw no difference |
| 416 µs (a serial 0x80 start) | **Serial mode**, 19,200 baud | Reading position, version, "current" and voltage by command |

**roboBASIC units:** position 100 = 1500 µs and 1 unit ≈ 1° = 10 µs, so roboBASIC's 10–190
range is about 600–2400 µs. That's consistent with the conversion planned for the ESP32
upgrade. Still check it with one servo.

## Reading the position (extended pulse mode)

```
Controller:  __|‾‾A‾‾|_B_| · · · · · · · · · released (pulled up) · · · · · · · |___F___
Servo:                     |__C__|‾‾‾‾‾‾‾‾‾ D = position pulse ‾‾‾‾‾‾‾‾|__E__|
```

| Step | Who | What |
|---|---|---|
| A | Controller | Drives the line high for **50 µs** |
| B | Controller | Drives it low for **at least 2 µs** (wait **about 10 µs** to avoid a glitch), then **releases** it (input, held by the pull-up) |
| C | Servo | Pulls the line low for **125 µs** |
| D | Servo | Releases it: the line goes high for **550–2450 µs**. **This width is the position**, in the same units as a command pulse. |
| E | Servo | Pulls it low for **250 µs** |
| F | Controller | Takes the line back and holds it low |

**Costs:**
- **The motor is switched off for the whole read** (about 2.9 ms). A joint under load sags
  slightly, and the robot twitches if every servo is read at once. That's normal: the
  RoboNova does the same.
- **The upside:** while being read, a joint can be **moved by hand**. That's how pose teaching
  works.
- **Don't read continuously while moving:** reading every 10 ms cuts speed and torque by
  over 50%. Read at start-up, in teach mode, or occasionally.
- After a read, **send a normal position pulse** to make the servo hold again.

## Serial mode (19,200 baud): read version, voltage, position

- **Electrical:** the same single wire, open-collector with a pull-up. **The levels are the
  opposite of a normal TTL serial port:** idle = low, start bit = high. An ESP32 UART can
  invert its signals in software (the `invert` option of `Serial1.begin`).
- **Format:** 8 data bits, no parity, **2 stop bits**.
- **Packets are 7 bytes:** `0x80`, command, data 1, data 2, checksum, then two `0x00` bytes.
  The servo fills in its two reply bytes over the `0x00`s.
- **Checksum:** `256 − (byte1 + byte2 + byte3 + byte4)`, keeping the low 8 bits. Hitec's own
  description (a plain sum) is wrong.

| Command | Data 1 | Data 2 | Reply 1 | Reply 2 |
|---|---|---|---|---|
| `0xE7` read version and ID | 0 | 0 | version | ID |
| `0xE8` read current and voltage | 0 | 0 | current (0–255) | voltage (0–255) |
| `0xE9` set speed, read position | ID (use 0) | speed | position high | position low |
| `0x00`–`0x7F` (the ID) set position | position high | position low | 0 | 0 |
| `0xEB` motor go/stop | 0 | 0 = stop, 1 = go | 3 | 3 (i-Bot couldn't make this work) |

Positions are in µs (1500 = centre).

Serial mode is more fiddly (the line has to switch between sending and receiving), and
there's no command to set IDs, so every servo needs its own wire anyway. **Use extended
pulse mode for positions.** Serial mode's voltage reading (`0xE8`) is a bonus to try later.

## Hardware: how a new controller can do this

The catch: the **PCA9685 boards in the ESP32 upgrade can only send pulses**. They can't
release the line or listen. Reading needs a pin that can switch between output and input.

| Option | How | For |
|---|---|---|
| **A. Bench test** | One servo on one ESP32 pin, with a **4.7 kΩ pull-up** | **Proving it works.** The sketch in `firmware\hmi_read_bench\` does this. |
| **B. Add-on to the ESP32 carrier** | Set the PCA9685s to **open-drain, inverted** output (they then release the line instead of driving it high), add a pull-up on each servo line, and use **two 16-channel analogue multiplexers** (CD74HC4067) to connect any one servo line to a single ESP32 pin for reading. The multiplexer select lines go on an I2C I/O expander (MCP23017), because the XIAO has no spare pins. | Keeping the ESP32 + PCA9685 design and adding position reading. More parts and more care with timing. |
| **C. Drive the servos straight from the processor** | A board with **24+ spare pins** (e.g. Teensy 4.1, or an ESP32-S3 DevKit with about 36 GPIO) drives and reads every servo on its own pin. No PCA9685s. | The cleanest electrically if position reading matters. The ESP32 carrier would be redesigned around the bigger board. |

**Voltage:** the MR-C3024 pulls the line up to 5 V, but **ESP32 pins aren't 5 V tolerant**.
Pull up to **3.3 V**. The servo's input is a transistor fed from its 3.1 V supply, so 3.3 V
pulses should work, but that's **the first thing the bench test checks**. If they don't, a
**BSS138 bidirectional level-shifter** board (the kind used for I2C) suits this open-collector
line exactly.

## Bench test

`firmware\hmi_read_bench\hmi_read_bench.ino` (XIAO ESP32-S3, no libraries):

```
Servo signal (grey/orange) ──┬── ESP32 pin D2
                             └── 4.7 kΩ ── 3.3 V
Servo + ── 6–7 V supply (bench PSU, current-limited)    Servo − ── supply − ── ESP32 GND
```

Serial commands (115200 baud):
- `r`: read the position once and print the pulse width, angle and roboBASIC value
- `m`: **monitor** (teach) mode: reads 5 times a second. The servo goes soft; move it by
  hand and watch the numbers.
- `h`: **hold** at the last position read (normal 50 Hz pulses)
- `c` / `+` / `-`: centre, or nudge ±10 µs, to check the scale against a protractor

**What it should show:** about 1500 µs at centre, and about 900 / 2100 µs at ±60°. If every
read times out, the servo isn't seeing the 3.3 V pulse: try the level shifter.

## Next steps

1. Run the bench test on one spare servo. That confirms 3.3 V works, the timing, and the
   10 µs-per-unit scale.
2. Read the MR-C3024's **zero-point** values for every servo in roboBASIC and note them. The
   new controller needs them to turn readings into the same angles.
3. Choose option B or C for the robot, and update the ESP32 add-on to match.
4. Add start-up reading and a teach mode to the ESP32 firmware.

## Sources

- `..\..\..\Third-Party\Docs\HSR-8498HB-Servo-iBot.pdf`: i-Bot, "Hitec HSR-8498HB Digital Servo
  Operation and Interface", rev 0.5 (2007)
- [RoboSavvy: HMI information (limor)](https://robosavvy.co.uk/Builders/limor/HMI_Info.html):
  command table
- [Arduino forum: Hitec servo HMI interface](https://forum.arduino.cc/t/hitec-servo-hmi-interface/17445)
- [RoboSavvy forum: HSR-8498HB and serial connection](https://forum.robosavvy.com/viewtopic.php@f=4&t=9182.html):
  a normal RS-232-to-TTL converter has the wrong polarity
- [Hitec robot servos serial communication (2007)](https://collab.dvb.bayern/download/attachments/71998708/hsr_serial_communication.pdf?version=1&modificationDate=1482371495160&api=v2)
