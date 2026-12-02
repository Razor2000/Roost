# Serial LCD display (fitted to your robot)

The previous owner fitted a **SparkFun serial LCD** to the controller's **LCD port**. Their
program uses it to show "I've come to drink your brains..", sensor readings and "Low Voltage".

## Off the robot, or in its backpack (the `on_robot` setting)

The add-on is `lcd-backpack`. Its `on_robot` setting says where the LCD is:

- **`false` (what Current fits): held off the robot**, above it, cabled to the LCD port by its
  three-wire lead (red, black, white). Nothing of it is on the robot: no weight, no place on the back,
  no floor contact ruled out or pressed. Its 25 mA and the LCD port still count, as the robot's battery feeds it
  down the cable.
- **`true` (the default): fitted in the printed backpack** (45 g, on the back), where tumbles land on it.

![The 2009 LCD held off the robot, cabled to the LCD port](wiring.svg)

Which wire is which pin is a guess (red 5 V, black ground, white signal) until the lead is traced.
It used to be part of *The LCD and sensors as found* (`../As-Found-Electronics/`, split by proposal 0094).

## roboBASIC

```basic
LCDINIT                  ' start the LCD
PRINT &HFE,&H01          ' clear the screen (SparkFun command byte 0xFE, then 0x01)
PRINT &HFE,&H80          ' cursor to line 1
PRINT "LONG= "
PRINT FORMAT(value,DEC)
PRINT &HFE,&HC0          ' cursor to line 2
```

## The firmware catch

The MR-C3024's stock firmware runs the LCD port at **4800 baud**. The SparkFun LCD needs **9600**.
The previous owner followed i-Bot's instructions (`../../Third-Party/Addons/LCD-Display/i-Bot-firmware-instructions.txt`) to flash
**i-Bot's custom firmware**. It's based on roboBASIC 2.72, sets the LCD port to 9600, fixes the
`POKE` command and adds faster I2C. **Your controller is probably running it.**

| File | What it is |
|---|---|
| `..\..\Third-Party\Addons\LCD-Display\firmware\c3024fi2c.hex` | i-Bot's custom firmware (LCD at 9600, faster I2C) |
| `..\..\Third-Party\Addons\LCD-Display\firmware\payload2.5.bin` | **Stock v2.5 firmware**, to go back to standard |
| `..\..\Third-Party\Addons\LCD-Display\firmware\roboflash.zip` | RoboFlash, the tool that loads either one onto the controller |
| `../../Third-Party/Addons/LCD-Display/I2CC-examples.zip` | i-Bot's I2C examples: SP03 speech, SRF02 sonar, CMPS03 compass, PCF8574 I/O expander, plus another firmware build and its notes |

## The firmware options (and why we keep what's there)

| Firmware | LCD port | Else | Risk |
|---|---|---|---|
| Hitec stock v2.5 (`payload2.5.bin`) | 4800 baud: the SparkFun LCD (9600) shows rubbish | Plain roboBASIC | Reflash |
| Hitec v2.72 upgrade (roboBASIC v2.72 offers it) | 4800 baud | Newer commands | Reflash |
| **i-Bot's 2.72-based build** (`c3024fi2c.hex`) | **9600 baud**: the SparkFun LCD works | `POKE` fixed, faster I2C (compass, sonar, speech modules) | Reflash; unofficial |
| Replace the controller (`../Controller-Upgrade-ESP32/`) | anything | Wi-Fi, an IMU, real-time telemetry, ROS 2 | New hardware |

So the "LCD firmware" is special only in its **LCD baud rate** (plus the `POKE` and I2C fixes).
The controller reports 2.7 and the LCD worked in 2009, so it is very likely i-Bot's.
`Development/Decisions/0004-no-firmware-reflash.md`: **we never reflash**. It works, and a
failed flash would leave the only controller dead. One more way out, if the controller were
ever back on stock firmware: SparkFun's SerLCD v2.5 can be told to run at 4800 itself
(command 0x7C then 0x0C, sent at its current 9600, from a USB-serial adapter), per its
datasheet: check which LCD board yours is first.

**Don't reflash anything yet.** First check the firmware version in roboBASIC's Controller
Information (see `Humanoid/RoboNova1/Getting-Started.md`, step 17). These files were downloaded around 2009 from
robosavvy.com (i-Bot's builder pages). They're community firmware, so treat them as unofficial.
