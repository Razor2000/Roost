# The previous owner's robot and files (2009)

This is from the previous owner's working folder (194 files, April-November 2009): their own
programs and official Hitec accessory manuals that are no longer online.

**Note (2026-11-10): the "previous owner" is the maintainer of this project.** These are their
own 2009 modifications and programs, rediscovered after years in storage. The docs keep the
"previous owner" wording because that's how the work was approached: as an unknown robot to
be worked out from its files and photos.

## What the owner's program says about the robot

**Confirmed 2026-11-09: these extra parts are still fitted to the robot.**

`Software\roboBasic\Previous-Owner\Full - with remote.bas` (3,551 lines, edited 2009-11-11). Its compiled
file (2009-11-20) was **the newest compile in the owner's folder, so it's probably the program
still loaded on the robot.** On power-up it:

1. plays "C-D-E" and shows **"I've come to drink your brains.."** on an LCD
2. switches all servos on **without reading their start positions** (`GETMOTORSET` is all 0), then
   moves to the standing pose
3. loops reading a **tilt sensor on AD0**, running the stand-up routines when the reading is
   below 30 or above 180
4. waits for the **IR remote** (`REMOCON`)

The code shows the robot was fitted with:

| Hardware | Where | Evidence |
|---|---|---|
| **Serial LCD** (SparkFun) | LCD port | `LCDINIT`, `PRINT &HFE,…` |
| **Tilt sensor** | AD0 | `robot_tilt` |
| **Distance sensor, "short/offset"** | AD1 | sonar test |
| **Light sensor** | AD2 | comment `2=Light` |
| **Distance sensor, "long/centre"** (probably the MaxSonar EZ1, whose datasheet is here) | AD3 | sonar test |
| **Battery-voltage monitor (code only)** | AD6, with a warning output on port 52 | `robot_voltage`: blinks and shows "Low Voltage" below about 5.8 V. **Its call in the main loop is commented out**, so it never runs. **Nothing is plugged into AD6** (checked on the robot 2026-11-24), so the divider was never fitted. To build it: `..\Addons\Voltage-Monitor\`. |
| **Extra servos on the right arm** | channel **15** (the right grip servo, which now swings the dart launcher to aim), channel **16** (the dart launcher's trigger servo, 100 = unloaded, 160 = loaded) | `dart_aim`, `dart_load`, `MOVE G6C` lines with 5-6 values; photos 3919-3922 |
| IR remote + sensor | AD7 | `REMOCON(1)` |

In the software each of these is its own add-on (proposal 0094, which split the old bundle
[`as-found-electronics`](../Addons/As-Found-Electronics/), kept as a record): the LCD
[`lcd-backpack`](../Addons/LCD-Display/) (held off the robot), the tilt sensor
[`tilt-sensor`](../Addons/Tilt-Sensor/), the short/offset distance sensor [`led-pair`](../Addons/LED-Pair/),
the [`light-sensor`](../Addons/Light-Sensor/) and the MaxSonar [`maxsonar-ez1`](../Addons/Sonar-MaxSonar-EZ1/).


### Remote keys in that program

These are the owner's original keys. For the improved version you'd load now
(`Programs\current\Owner-Safe-Start.bas`), the full, current table is under **Remote controls** in
`Software\roboBasic\README.md`: keys 1, 9 and the 2nd-row arrows work differently there.

| Key | Action |
|---|---|
| 1 | aim and fire the dart |
| 2 | toggle **autonomous sonar walking** (walks forward; if something is within range, looks right, then left, then turns round) |
| 3 | load/unload the dart launcher |
| 4 | sit with hands up |
| 5 | raise a foot |
| 6 | body move |
| 7 | flap arms |
| 8 | right then left shoot |
| 9 | handstand |
| 0 | fast walk |
| ▲▼◀▶ | walk and step |
| A / B | left and right attack |
| C | step forward-left |
| E / F | play a note |
| \* / # | turn |
| P2 | stand up from lying on its back |
| ▲ (2nd row) | forward tumble |

It also contains Matt Bauer's exercise routines (push-ups, crunches, leg lifts and so on) and
moves like grab, jump, smash and kung fu.

### What the photos show (`Media\3919.jpg` to `3925.jpg`, taken 2026-11-09)



| Seen | Photo | Matches |
|---|---|---|
| **3D-printed, spring-loaded dart launcher** on the front of the right grip, in place of the thumb. It has a **Futaba S3115 micro servo** as the trigger catch and a **Sharp IR distance sensor** riding on it. | 3919-3922 | ch 15 aims and ch 16 fires. The Sharp may be the "offset" sensor on AD1, or the shoulder LED-pair sensor may be. Details: `Addons\Dart-Launcher\README.md` |
| **MaxSonar EZ1** (round mesh transducer) fixed in the middle of the chest plate | 3923 | the "long/centre" distance sensor on AD3 |
| **Multiplex/Hitec tilt sensor #136062** glued inside the back cover; brown/red/orange lead to the top header bank | 3925 | tilt on AD0 |
| **CdS light sensor** (photocell) on a taped strip on a shoulder next to the head, held with red Velcro | 3924 | light sensor on AD2 |
| Two 5 mm LEDs (one clear, one dark-tinted) at the end of the same strip | 3923, 3924 | **a homemade distance sensor** (confirmed by you): an infrared emitter and receiver pair. It's short-range, so it may be the "offset" sensor on AD1. The Sharp sensor on the dart launcher is the other candidate. |
| Small metal-can module on red Velcro on top of the head, yellow and blue wires | 3924 | probably the IR remote receiver, moved to the head for line of sight. Not confirmed: its yellow/blue wires seem to go to the header beside the serial jack, not the AD7 end. |
| An **unplugged 3-pin extension lead** hanging loose by the head | 3924 | not known: something may be disconnected |
| A 4-wire red/green/blue/black cable running from the arm area to the board | 3919, 3925 | not known: possibly the Sharp sensor's extension |
| **The LCD** is out of shot. It connects with a **3-wire red/black/white lead** (confirmed by you), which plugs into the header beside the serial jack. | 3925 | the LCD port |
| The controller chip's label reads **"V2.5 08.04"**; the battery and charger sockets have nothing plugged in | 3925 | see the firmware note below |

A straight-on photo of the top header bank (the row with the serial jack, between SCL and AD7)
would show exactly which sensor plugs into which port.

### The custom firmware question

**Answered 2026-11-09 (Controller Information):** **firmware 2.7**, controller ID 2, 64 KB
memory, 190 bytes of variables, 5 stacks, checksum 304B. The chip's "V2.5 08.04" label is the
factory original; **the controller has since been reflashed to 2.7**. That's either Hitec's own
v2.72 upgrade (which roboBASIC v2.72 offers on first upload) or i-Bot's 2.72-based custom LCD
firmware. The owner's LCD program suggests i-Bot's, but this window can't tell them apart.
Either way: **use roboBASIC v2.72**, and don't reflash anything.

At the same check the previous owner's program had been replaced by a 22-byte program
("Untitled", uploaded 2026-11-09 20:41), i.e. `Software\roboBasic\Safe-Idle.bas`.

`Third-Party\Addons\LCD-Display\i-Bot-firmware-instructions.txt` is i-Bot's instructions for making the SparkFun LCD work. That needs
**i-Bot's custom firmware** (`c3024fi2c.hex`, flashed with RoboFlash), which runs the LCD port at
9600 baud and is based on roboBASIC 2.72. Because the owner's program relies on the LCD, **the
controller may be running that firmware, not stock v2.5.** `Third-Party\Addons\LCD-Display\firmware\payload2.5.bin` is
the file for putting stock v2.5 firmware back.

## Where the owner's files are now

The original `RoboNova-1` folder was sorted on 2026-11-09. Useful files were moved into the
project; duplicates of the CDs and anything not needed went to the **Windows Recycle Bin**
(168 files, 398 MB), so they're still recoverable.

| Now in | What |
|---|---|
| `Software\roboBasic\Previous-Owner\` | `Full - with remote.bas`, `Exercise.bas`, `new.bas`, two owner-modified factory templates, `Servo Group List.txt` (`Exercise.bas`, Matt Bauer's, is in `Third-Party\` with them) |
| `Media\Previous-Owner-Videos\` | Two phone videos from 2009-10-08 |
| `Third-Party\Addons\LCD-Display\` | i-Bot's firmware instructions (was `ToDo.txt`), custom firmware, stock-firmware restore (`payload2.5.bin`), RoboFlash, I2C examples |
| `Addons\Gripper-Hands\` | Hitec Robonova Grip L/R #138080 manual |
| `Addons\Wireless-Controller-2.4GHz\` | Hitec 2.4 GHz wireless controller #136080 manual |
| `Addons\Accelerometer\` | Hitec 2-axis accelerometer #136064 manual |
| `Addons\Tilt-Sensor\` | Hitec tilt sensor spec |
| `Addons\Gyro\` | GWS PG-03 sheet and a saved copy of the theoddrobot gyro how-to |
| `Addons\Sonar-MaxSonar-EZ1\` | MaxSonar EZ1 datasheet |
| `Addons\Bluetooth\` | `BTRobonova101-Palm-app.zip` (2008 Palm PDA controller + MECH Puppeteer template) |
| `Software\roboBASIC-v2.72\`, `Software\SimROBOT\` | roboBASIC v2.72 installer; SimROBOT simulator |
| `RoboBASIC-Windows-fix\original-fixes\vista-2009-hitec\` | Hitec's 2009 Vista OCX fix |
| `Docs\` | `../Third-Party/Docs/HSR-8498HB-sheet.pdf`, `../Third-Party/Docs/RoboNova-1-brochure.pdf`, and this file |

**Recycled:**
- exact copies of CD1/CD2 (including the Japanese and Korean manuals and installers) and of
  files already in the project
- `.obj` compiled files (roboBASIC rebuilds them)
- an older roboBASIC 2.5 build
- unpacked copies of zips that were kept
- 2009 Vista FTDI cable drivers (Windows 11 installs its own)
- a C# test app for a Kondo KHR-1 robot
- Microsoft's Bluetooth developer kit
- two broken "404 Not Found" downloads
