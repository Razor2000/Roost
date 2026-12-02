# 0081: The RoboNova's ports, and its programs made for them

| | |
|---|---|
| **Status** | Accepted (the maintainer, 2026-11-28) |
| **Opened** | 2026-11-27 |
| **Robots** | Humanoid/RoboNova1 (every variant) |
| **Area** | Its `robot.json`, its link and display add-ons, its program templates (`Software/roboBasic/`, `Software/roboBasic/make_probe.py`); the shared side is proposal [0080](../../../Development/Proposals/0080-the-controller-and-how-it-talks.md) |
| **Issue** | (none yet) |

## The problem

The RoboNova's programs each decide for themselves how they talk: `ETX 4800` and `ERX 4800`
typed into every template, `MUSIC` for its jingles, `PRINT` to the LCD, `REMOCON` for the IR
remote, in a different mix in each. So a program written for the Bluetooth module can't run
usefully on Stock, and Stock's version is written again by hand (the show-me probe,
[0076](0076-show-me-probe.md)).

## The idea

The RoboNova's part of [0080](../../../Development/Proposals/0080-the-controller-and-how-it-talks.md):
its ports written down once, its add-ons filling them, and its templates saying what they mean,
so each program is made for the variant it runs on.

### Its ports

| Port | On the MR-C3024 | Way | Carries | How the PC reaches it | Filled by |
|---|---|---|---|---|---|
| **uart** | ERX/ETX header | both | commands, readings, status | serial (Web Serial) | the Bluetooth module (Promi-ESD, 4800), the HC-05, or a USB-TTL lead: one at a time |
| **display** | LCD port | out | status, readings | camera, or the person | the LCD backpack (9600 with i-Bot's build, which `firmware.json` says it likely has; 4800 on Hitec's) |
| **buzzer** | on the board | out | status | microphone, or the person | built in |
| **analog_in** | AD header, AD0 to AD7 | in | readings, commands | (through the program) | sensors; the IR receiver takes **AD7** (its `"pins"`), the manual's port for it: an add-on, not built in (the maintainer, 2026-11-28) |
| **program** | programming jack (RS-232) | in | programs | native tool (roboBASIC) | built in |

The ESP32 head (a controller add-on) brings its own ports and fills **uart**: the PC reaching
the ESP32 reaches the MR-C3024 through it (0080, "Add-ons fill ports").

### What each variant can then do

| Variant | How it answers | So |
|---|---|---|
| Stock | Signs only (beeps) | The show-me probe, step beeps on the power ramp, the IR remote for commands |
| With the LCD backpack, no link | Signs only: beeps or the LCD, as picked (never both) | With the LCD picked, each step's number and readings as text, read from the video |
| With the Bluetooth module, or a USB-TTL lead | Live | The probe, Drive and the readings, mapping |
| With the ESP32 head | Live | As with the Bluetooth module, through the ESP32 |

### Its programs

Each template's own output lines become `say_step`, `say_reading`, `say_fault` and `say_done`,
and its input becomes `hear_command`, with the RoboNova's commands listed once, in one list for
all its programs (the letter on a link, the IR key on the remote). Each program is made **live**,
**beeps** and **LCD** (one build per way of answering, never beeps and LCD together, the
maintainer, 2026-11-27); beeps count only
the steps a template marks, and the start-up jingle stays, changed if need be so it can't be
mistaken for a count. **The USB-TTL lead runs at its own, faster baud** (the maintainer,
2026-11-27), so the live programs get a build for each: the Bluetooth module's at 4800 and the
lead's at its baud (roboBASIC's `ETX` and `ERX` take the baud as a fixed number, compiled in).
Which baud the lead uses (9600 or more, up to what the controller's ERX/ETX takes) is set from a
test at the robot. Today's programs, and what each says or hears:

| Program | Today | Needs |
|---|---|---|
| `Mapping-Robot` | ETX lines, ERX letters, IR Power key, jingles, an LCD line | live |
| `Probe` (`make_probe.py`) | ETX lines, ERX letters | live; its beeps build is the show-me probe (0076) |
| `Calibration`, `Calibration-Simple`, `Zero-Check`, `Power-Test` | ETX lines, LCD lines, jingles, the IR remote | status (readings where it can) |
| `Routines` | IR keys, LCD lines, jingles | commands (the IR remote is enough) |
| `Owner-Safe-Start` | mostly LCD lines and jingles, the IR remote | status |

The Bluetooth builds must send exactly the lines they send today (`test_robot_program.py`
checks), so Mapping-Robot's protocol and the Control Room's reading of it don't change.

## Why it's worth it

Stock gets every Get it working program it needs from the same templates as the Bluetooth
variant, and the LCD backpack is used by every program once it's fitted, without editing them.

## What it would change

- `robot.json`: `"controller"` as a section with the ports above; the Bluetooth, HC-05, USB-TTL
  and LCD add-ons' `addon.json` say how the PC reaches them and their baud (impact `"pc"` and
  `"baud"`, `Software/addons.py`; the Control Room's Real then follows them: 0080, step A2e).
- `Software/roboBasic/*.template.bas` and `make_probe.py`: what they say and hear, not how;
  `regenerate_all.py` makes the live, beeps and LCD builds of each. The generated `.bas` files change
  (made again, never edited).
- 0076 becomes the probe made for Stock: its text changes to match once 0080 is accepted.
- **Safety:** every build is a new program to compile and try lying down, hand near the switch;
  the IR Power key stays a stop only in programs that listen for it (Hazard Log, with 0080's line).

## How we'd know it works

PC-tested: each program's live, beeps and LCD builds, `test_robot_program.py` checking the lines,
the beeps and the LCD text. Then compiled in roboBASIC (64 KB is the limit) and robot-tested
by the maintainer, a variant at a time, with a date.

## Open questions

- **Which steps each program counts by beeps:** marked in each template as it's rewritten.
- **What the LCD build shows in 16x2:** each step's number and its readings, in short lines the
  video can read; the line layout is set as the first template is rewritten.

## Discussion

- 2026-11-27: written with 0080, at the maintainer's request.
- 2026-11-27, the maintainer (0080's questions): one build per answer, beeps only where marked,
  the start-up jingle kept and distinct, one commands list for the robot. The text above matches.
- 2026-11-27, the maintainer: the USB-TTL lead at its own baud (so a live build for it too).
- 2026-11-27, the maintainer: with no link, one sign is picked, beeps (heard through the
  microphone) or the LCD (read from the video), never both; so a beeps build and an LCD build.
- 2026-11-28, the maintainer (0080's port format): the IR receiver is an add-on that fills the **ir**
  port, not built in; the buzzer and the programming jack are the built-in ones. The table above is
  changed to match. The add-on is written: [`Addons/IR-Receiver/`](../Addons/IR-Receiver/README.md) (2026-11-28).
- 2026-11-28, the maintainer: **Stock has the IR receiver fitted** (as sold, with its remote), so
  Stock's add-ons list it, and every variant made from Stock keeps it unless it's taken off.
- 2026-11-28, the maintainer: the IR receiver added to Stock's add-ons in `../variants.json`, so Current
  keeps it too; Gyros, compass, turning head takes it off (its Sharp IR needs AD7). No variant's stages
  change (each already redoes every one).
- 2026-11-28, the maintainer: **accepted** as written; its ports built now as 0080's step B2, its
  programs part in phase 6 (`NEXT-STEPS.md`). For B2: the Bluetooth module says `"pc": "serial"`,
  `"baud": 4800`; the HC-05 and the USB-TTL lead become add-ons when they're here (the lead's baud from
  its test at the robot); the sign ports say how the Control Room takes them in (the LCD port
  `"camera"`, the buzzer `"microphone"`).
- 2026-11-28, B2 built: the table's **ir** row corrected to the hardware: the IR receiver plugs into
  **AD7** (manual pp. 52-53, `../Addons/IR-Receiver/`), so it's an `analog_in` pin by name, not a port
  of its own, and two add-ons wanting AD7 are caught (0087's pins). `robot.json`'s ports are the
  table's (ERX/ETX empty until a link add-on, the LCD port until the backpack, the buzzer and the
  programming jack built in, AD0 to AD7 named; the `i2c` and `digital_in` counts kept as they were);
  the ESP32 head `provides` its USB (serial), Wi-Fi (websocket) and two I2C ports. So Stock has no live
  link (the Control Room's Real is off, saying why), and Current and the gyros-head variant reach
  the PC over serial.
