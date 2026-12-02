# Bluetooth

**Hitec/Multiplex Robonova Bluetooth Module (#136061)**, an Initium **Promi-ESD**.

## Specs

- Class 1, range up to 100 m
- 3.3 V supply, UART serial
- 27 × 27 × 14 mm board, with MMCX stub antenna and 15 cm antenna cable
- Factory baud rate is 4800. Use PromiWIN to set the baud rate and mode (0-3).

## What it looks like fitted (from Hitec's guide)

The module is a green board about 27 × 27 mm with a **silver shield can**, a short gold
antenna cable and a **black stub antenna** (about 5 cm):

![The module](../../Third-Party/Addons/Bluetooth/images/bt-module.jpg)

It sits **inside the chest, under the head**, with the antenna standing up at the back
beside the head:

![Fitted in the chest](../../Third-Party/Addons/Bluetooth/images/bt-fitted-in-chest.jpg)

A **4-wire lead** goes to the top-left header of the MR-C3024:

| Wire | MR-C3024 pin |
|---|---|
| **black** | GND |
| **red** | **5 V** (Hitec's warning: only ever on a 5 V pin) |
| **yellow** | **ERX** |
| **blue** | **ETX** |

![Wired to the controller](../../Third-Party/Addons/Bluetooth/images/bt-wired-to-mr-c3024.jpg)
![Wiring diagram](../../Third-Party/Addons/Bluetooth/images/bt-wiring-diagram.jpg)

**On your robot: found (2026-11-10, `Media\002.jpg`).** With the chest cover off, a green
board sits **inside the chest, just under the head**, wrapped in clear heat-shrink on red
Velcro. It has a **mini-USB socket** and a **white serial connector** (marked "A2"). That
matches the Hitec kit's **submodule**, which has a "USB Power Cable Connector" and a "Serial
I/F Cable Connector", and it's exactly where Hitec's guide fits the module.

**Not yet seen:**
- **The radio module** (the Promi-ESD with its silver shield) should be on the far side of
  that board.
- **The stub antenna.**

**The lead to the controller: confirmed on the robot (2026-11-24).** The yellow and blue wires go to
ERX/ETX, as the table above says. The **red power wire is on a servo channel**, not on the serial header:
the **last but one channel on the left of the board** (looking at the robot's back). By Hitec's diagram,
that's probably channel 1, but this hasn't been confirmed. A servo header's V pin may carry the battery
voltage rather than 5 V, so **measure red to black at that plug** with a multimeter, given Hitec's
5 V warning above.

**Where Hitec puts the power (checked 2026-12-01 against the guide's page 3, the paper copy in
`../../Third-Party/Addons/Bluetooth/paper/`):** all four wires go to the **top-left header (J5)**:
black and red to that header's **GND and 5 V pins**, yellow and blue to its ERX and ETX signal pins.
Not a servo channel, and not an AD port as such. The two top headers (J5: SCL to RX; J6: AD0 to AD7)
are three rows deep, ground, 5 V and signal (Hitec's MaxSonar sheet labels J6's rows GND, 5V,
Signal), so the 5 V and GND pins in **any** column of them are the same 5 V supply the sensors use:
an empty AD port's (AD4 to AD6) or ERX's own column gives the module what Hitec intended. The side
headers (servo channels) are the ones whose V pin is likely the battery's voltage (up to 7.2 V on the
LiFePO4 pack) rather than 5 V. **Not yet measured on this board:** check 5 V between a top header's
V and G pins, and red to black at the module's current servo plug, before moving it.

Earlier notes, from photos 3924 and 3925: the part inside the back panel is the Multiplex
**tilt sensor**. A **puzzle** that the module may explain:
- **On the head:** the yellow and blue wires lead to a small three-legged metal-can part on
  red Velcro, which looks like an **IR receiver**.
- **At the board:** yellow and blue wires go into the **top-left header, right-hand end**,
  which is where Hitec puts **ERX/ETX**, not AD7 (the IR input).

The likeliest explanation now is that those **yellow and blue ERX/ETX wires are the Bluetooth
module's lead**: Hitec's module uses exactly those colours. They run up past the head, and
the module sits just below it.

**To check:** trace the yellow and blue wires from the ERX/ETX pins and confirm they reach the
module rather than the part on the head.

## Fitting and use

- **Fitting:** remove the head and shoulder section; the module sits inside the torso.
- **Connection:** it goes to the MR-C3024's **ERX/ETX** port, not the PC programming jack.
  That makes it good for remote-controlling the robot from a roboBASIC program.
- **Programming over Bluetooth:** users found uploading programs over it slow and unreliable,
  so keep the serial cable for programming.

## Files here (copied from your CD2)

- `../../Third-Party/Addons/Bluetooth/Hitec-Robonova-Bluetooth-Module.pdf`: Hitec's 3-page guide (specs, PromiWIN setup,
  fitting photos)
- `../../Third-Party/Addons/Bluetooth/paper/`: that guide's three pages as the paper copy that came
  with the robot (photographed 2026-12-01). The same as the PDF: Bluetooth 1.2, class 1, 4800 baud by
  default; black GND, red 5 V (**5 V pin only**), yellow ERX, blue ETX on a v2.5 controller (v2.3 or
  earlier may differ).
- `../../Third-Party/Addons/Bluetooth/Controller-136067/Robonova-Bluetooth-Controller-136067-paper.jpg`:
  the gamepad's sheet, paper copy, beside its PDF.
- `../../Third-Party/Addons/Bluetooth/Promi-ESD_UserManual_V2.0.pdf`: full module manual
- `Promi-ESD_Setup(En).exe`: the PromiWIN configuration tool, for setting baud rate and mode
  from the PC

## Sources

- CD2 `manuals\bluetooth.pdf`, `manuals\Promi-ESD_UserManual_V2.0.pdf`
- [RoboSavvy: Bluetooth for Robonova-1](https://forum.robosavvy.com/viewtopic.php@f=4&t=5908.html)

## Program

- `../../Third-Party/Addons/Bluetooth/bluetooth.bas`: roboBASIC template for remote control through the Multiplex module (from
  [sc-robonova-archive](https://github.com/sherckuith/sc-robonova-archive) `22_bluetooth`).
  Other brands of module may need changes.
- `..\..\Third-Party\Software\roboBasic\Movement-Templates\Overall_modification_bt.bas` is the factory template adapted
  for Bluetooth.

## Controlling it: the "Bluetooth controller" side

Hitec/Multiplex did make a Bluetooth gamepad, the **Robonova Bluetooth Controller #136067** (see `Controller-136067`). The module itself is a wireless **serial link**:
any Bluetooth device that can send serial characters can drive the robot, as long as a roboBASIC
program on the robot is listening.

### What the robot expects (from `../../Third-Party/Addons/Bluetooth/bluetooth.bas`)

- The program talks over **ETX/ERX at 4800 baud**, which is also the module's factory setting.
- On start-up the robot plays a tune, stands up, and sends the text **`Ready `** back over Bluetooth.
- It then waits for **one ASCII character per command**. Sending the same key twice in a row is
  ignored, so send something else (or nothing) between repeats.

| Send | Byte | Action |
|---|---|---|
| `A` | 65 | Bow |
| `B` | 66 | Hands up |
| `C` | 67 | Sit down |
| `D` | 68 | Sit with hands up |
| `E` | 69 | Raise a foot |

To add more commands, copy the `IF RxIn=… THEN GOTO k…` lines and point them at the template's
other motion routines (`k6`, `k7` and so on).

### Controller apps from the time (Windows XP / Pocket PC era)

| App | By | What it was |
|---|---|---|
| **RoboControl PPC II** | Pev, bipedrobots.co.uk (2007) | Pocket PC app with 32 functions: 27 on-screen buttons plus 5 joystick actions. It came with a roboBASIC template, including example code for gyros and the **Bauer Independents RN-1 grippers on servo ports 10 and 11**. Tested with a SparkFun BlueSMiRF; the authors expected the Hitec module to work too. |
| **BioBlue PC** | Pev, bipedrobots.co.uk | Free (nag-screen) Windows app with 119 configurable keys plus arrow keys, made for the Samsung UMPC. It came with a RoboNova template. |
| **MECH Puppeteer v1.01** | Matt Bauer, Bauer Independents (2006) | Windows test tool for Bauer's own Bluetooth module, similar to roboRemocon. The notes are in `..\..\Third-Party\Docs\mech-puppeteer\`. |

These downloads are only partly archived, and they won't run on modern phones.

### Doing it today

- **A PC** with Bluetooth: pair with the module (it appears as a COM port), then use any serial
  terminal at 4800 baud and type `A`-`E`.
- **An Android phone:** the Promi-ESD is classic Bluetooth serial (SPP), so a "Bluetooth serial
  terminal" app with buttons set to send `A`, `B`, `C` and so on works as a controller.
  **iPhones can't** use classic Bluetooth serial.
- **No Hitec module?** A modern serial module such as an **HC-05** can stand in, but:
  - its default speed is 9600 baud, so either change the program's `4800` to `9600` or set the
    module to 4800 with AT commands
  - it uses 3.3 V logic, so check the MR-C3024's ETX/ERX voltage and add a level shifter if it's 5 V
  - it needs its own 3.3-5 V supply
- Users found uploading programs over Bluetooth slow and unreliable, so keep the serial cable for
  programming.

### Switching between the gamepad and the PC

No rewiring is needed: the module stays on ERX/ETX, and the robot's program reads one byte with
`ERX 4800` whichever device sent it. What decides who can connect is the module's **operation
mode**, stored in the module (Promi-ESD manual, pages 15-16):

| Mode | What the module does |
|---|---|
| 0 | Waits for AT commands and connects to nothing (the factory default) |
| 1 | Calls the **last device it connected to**, and nothing else can find it |
| 2 | Accepts a connection **only from the last connected device** |
| 3 | Accepts a connection from **any device** |

**Your module (read over its submodule on 2026-11-30, `AT+BTINFO?` at 4800 baud):** firmware
`ESD100v1.1.1`, name `ESD100v1.1.1-07A62B`, **mode 3**, authentication and encryption **off** (`0,0`),
hardware flow control on. It answers only at **4800** and only with the port's RTS/DTR lines on.
This older firmware answers `ERROR` to `AT+BTKEY` (with or without quotes), so the PIN can't be
changed the manual's way. Windows asked for a PIN and refused `1234` and `0000`, so the module was
factory-reset (`AT&F`, the same as PromiWIN's reset), which leaves it at 9600 baud in mode 0, then
set back with `AT+BTMODE,3`, `AT+UARTCONFIG,4800,N,1,1` (this firmware wants the fourth value, the
flow control: the manual's three-value form answers `ERROR`) and `ATZ`. It read back the same as
before, and **Windows then paired with `1234`** (2026-11-30). Its Outgoing port is the "Standard
Serial over Bluetooth link" whose ID ends in the module's address `00019507A62B` (COM4 on this PC).
Text went both ways between that port and the submodule's wired port (PC-tested, robot not
connected).

**The module tells the robot when a device connects:** with S10 = 1 (its setting before and after
the reset) it sends `CONNECT` and the device's address down ERX when a link opens, and `DISCONNECT`
when it closes. A program reading one character per command sees those letters as commands
(`C` and `E` are both commands in `bluetooth.bas` and `Owner-Safe-Start.bas`). The module stays as it
is (the maintainer, 2026-11-30): the programs will read the lines instead, and use `CONNECT` to
confirm the link at start-up (proposal
[0097](../../Proposals/0097-the-bluetooth-connect-message.md), *Discussing*). Until then, connect
before starting a program that reads ERX.

**To the PC, first try (works in mode 3):**
1. Switch the **gamepad off**: the link takes one device at a time.
2. Power the robot. In Windows 11, Settings, Bluetooth & devices, Add device: look for a name like
   `PSDv…`. The PIN is **`1234`** unless it's been changed.
3. Under More Bluetooth settings, **COM Ports**, note the **Outgoing** port.
4. Open that port in a serial terminal and type the gamepad's codes as letters. With
   `Owner-Safe-Start.bas` running: `E` Up, `B` Down, `D` Left, `C` Right, `G` L, `F` R, `I` A,
   `J` B, `H` C, `A` D, `K` Start (the table is in `Controller-136067`). Send something else
   between two of the same key.

**Back to the gamepad (mode 3):** close the terminal, disconnect or remove the module in Windows'
Bluetooth settings, and switch the gamepad on.

**If the PC can't find it (mode 1 or 2), change the mode over a wire:**
1. Take off the head and shoulders, unplug the module's lead from the controller, and connect the
   module to the PC through its submodule: mini-USB for power, the white serial connector for data.
   Hitec's guide shows the RoboNova serial cable used for this (a USB-serial adapter on a modern
   PC). How your submodule is wired hasn't been checked.
2. Install and run PromiWIN (`../../Third-Party/Addons/Bluetooth/Promi-ESD_Setup(En).exe`) at 4800
   baud. **Write down the current mode first**: it's what you'll put back.
3. Device Setting: choose **MODE3**, then Apply. Reconnect the lead to ERX/ETX and pair the PC as
   above.

**Putting it back after a mode change:**
- **It was mode 3 or 2:** leave it in mode 3. The gamepad and the PC both work, one at a time, so you
  switch by turning devices on and off.
- **It was mode 2 and you want the lock back:** connect the gamepad once (PC disconnected) so it's
  the last connected device, then set MODE2 in PromiWIN.
- **It was mode 1:** in PromiWIN, Connection(out), Search, pick the gamepad and Connect, then set
  MODE1 again.

**In mode 1 or 2 the module locks to whatever connected last**, so a PC connection then leaves the
gamepad shut out until it's re-paired as above. The red wire's voltage at its servo plug is still
to be measured (above) before powering it.

### Sources

- `../../Third-Party/Addons/Bluetooth/bluetooth.bas` (from [sc-robonova-archive](https://github.com/sherckuith/sc-robonova-archive))
- [RoboControl PPC II (archived)](https://web.archive.org/web/2008/http://www.bipedrobots.co.uk/index.aspx?id=316),
  [BioBlue PC (archived)](https://web.archive.org/web/2008/http://www.bipedrobots.co.uk/index.aspx?id=294)
- [RoboSavvy: Bluetooth PPC Controller](https://forum.robosavvy.com/viewtopic.php@f=4&t=1109.html)

## Replacing the module: a USB-serial lead or an HC-05

If the Hitec module won't connect, either of these goes on the same **ERX/ETX header** in its place.
Unplug the old module's lead first. Both drawings are **estimates**: neither has been built or tried
on the robot, and the header's pin order is drawn for clarity, so go by the labels on the board.

The MR-C3024's serial port is **TTL-level**: the roboBASIC command manual says a PC needs a MAX232
converter to reach it. So it suits a TTL adapter or module, not a PC's RS-232 port. Its voltage
hasn't been measured: with the robot on, measure **ETX to GND** (about 5 V expected) and, for the
HC-05, the header's **5V to GND**, before connecting anything (hazard C2,
[Hazard-Log.md](../../../../Development/Hazard-Log.md)).

### Wired: a CH340G USB-TTL stick (`usb-serial-lead.svg`)

![CH340G stick on the serial header](usb-serial-lead.svg)

- A **CH340G stick**: a USB-A plug on one end and six pins on the other (GND, RXD, TXD, 3.3V, VCC,
  5.0V), with a jumper that joins VCC to 5.0V or to 3.3V. Put it **across VCC and 5.0V** for the robot,
  so it sends at 5 V. The CH340G's driver comes from Windows Update. Avoid CP2102 boards: most have no
  jumper and send at 3.3 V. Avoid cheap FT232RL boards too: they often carry copied chips that
  FTDI's driver may refuse.
- **Three wires** (female-to-female jumper wires): GND to GND, stick **TXD to ERX**, controller **ETX
  to stick RXD**. The 3.3V pin and the header's 5V stay empty, as the robot runs on its own battery.
- Windows gives it a COM port as soon as it's plugged in. Use it at **4800 baud**, like the module:
  the probe page, or a serial terminal typing the gamepad's letters.
- The same adapter is what PromiWIN needs to change the old module's mode (above).

### Wireless: an HC-05 (`hc05-lead.svg`)

![HC-05 on the serial header](hc05-lead.svg)

- An **HC-05 on a ZS-040 board** (the six-pin one that takes 3.6-6 V on VCC). Classic Bluetooth serial,
  like the Hitec module: Windows and Android pair with it; iPhones can't.
- **Four wires:** VCC to 5V, GND to GND, HC-05 **TXD straight to ERX**, and controller **ETX through a
  divider to RXD**: R1 1k in line, R2 2k2 from RXD's side to ground, which brings 5 V down to about
  3.4 V for the HC-05's 3.3 V input. STATE and EN stay empty. The drawing shows 4-band resistors. The
  1% metal-film kits sold now have 5 bands: 1k is brown, black, black, brown (then brown), and 2k2 is
  red, red, black, brown (then brown). If unsure, check them with the multimeter.
- **Buy the 6-pin HC-05** (STATE, RXD, TXD, GND, VCC, EN, with a small button), not the 4-pin HC-06,
  which can't be set the same way.
- The HC-05's 3.3 V output into ERX is near the bottom of what a 5 V input reads as high; most do. If
  the robot ignores it, add a level shifter on that wire.
- **Set it to 4800 baud first** (it comes at 9600), on the bench with the CH340G stick
  (`hc05-setup.svg`, below). Move the stick's jumper **across 3.3V and VCC**, so it sends at 3.3 V
  and needs no resistors. Wire four jumper wires:
  - the stick's 5.0V to the HC-05's VCC
  - GND to GND
  - the stick's TXD to the HC-05's RXD
  - the HC-05's TXD to the stick's RXD

  Hold the HC-05's button while plugging the stick in, so it starts in AT mode at 38400 baud. In a
  serial terminal, with lines ending CR+LF, send `AT`, then `AT+UART=4800,0,0`, and check each answers
  `OK`. Move the jumper back to 5.0V before using the stick on the robot. The HC-05's PIN is usually
  `1234`.

  ![Setting the HC-05 to 4800 baud](hc05-setup.svg)
- The Hitec gamepad (`Controller-136067`) is paired to the old module, so it won't work with the HC-05.

## BTRobonova Palm app (`../../Third-Party/Addons/Bluetooth/BTRobonova101-Palm-app.zip`)

A 2008 Palm OS (3.0-5) Bluetooth controller app by Joerg Pohl (roboter-teile.de), with an
English or German `.prc` and a roboBASIC template based on MECH Puppeteer. It's only useful if
you have an old Palm with Bluetooth. Kept from the previous owner's files.
