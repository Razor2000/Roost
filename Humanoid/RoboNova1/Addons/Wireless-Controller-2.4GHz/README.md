# 2.4 GHz wireless gamepad

`../../Third-Party/Addons/Wireless-Controller-2.4GHz/2.4ghz_wireless_controller_template.bas` is a roboBASIC program for a PlayStation-style
2.4 GHz wireless gamepad. It was written by Thomas Heilmann at robonova.de (Hitec/Multiplex
Europe). The gamepad's receiver plugs into the controller's **ETX/ERX** serial port.

## How it talks (from the program)

- The robot works at **19,200 baud**. It sends `a`, reads back one byte of button states, then sends
  `b` and reads a second byte.
- Each **bit = one button**, and **0 = pressed**.

| Byte `a` bit | Button | Move | Byte `b` bit | Button | Move |
|---|---|---|---|---|---|
| 0 | Select | move14 | 0 | L2 | move12 |
| 1 | L3 | (none) | 1 | R2 | move10 |
| 2 | R3 | (none) | 2 | L1 | move11 |
| 3 | Start | move13 | 3 | R1 | move9 |
| 4 | Up | walk forward | 4 | Triangle | forward punch |
| 5 | Right | step right | 5 | Square | right attack |
| 6 | Down | walk backward | 6 | Cross | move8 |
| 7 | Left | step left | 7 | Circle | left attack |

## Power

The program and archive don't say what powers the gamepad. Similar robot gamepads of this type
(Lynxmotion PS2 V4, Joy-it SBC-WLGamepad) run on **2 × AAA batteries** under a screwed cover on
the back, and aren't rechargeable. Check yours for a battery door or a charging socket. The
receiver is powered from the robot.

Source: [sc-robonova-archive](https://github.com/sherckuith/sc-robonova-archive) `21_wireless_controller`
(untested by the archive author).

## Found: Hitec's official manual, #136080

`../../Third-Party/Addons/Wireless-Controller-2.4GHz/Hitec-2.4GHz-Wireless-Controller-136080.pdf` (2008, 4 pages) is the official manual.
Extra facts it adds:
- An **adapter board** connects the receiver to the MR-C3024 (GND / +5 V / Data).
- **Byte `b` button bits per the manual:** 4 = Triangle, **5 = Circle**, 6 = Cross, **7 = Square**.
  The template's comments have 5 and 7 swapped; trust the manual.
- **Analogue sticks:** send `c`/`d` for the right stick's X/Y and `e`/`f` for the left stick's
  (0x00-0xFF).
- **Button pressure:** send `g` to `r` for each button's pressure (0x00-0xFF).
- **Vibration:** send `F` for the left motor and `v` for the right, preceded by a strength
  character `-`, `0`-`9`, `A`-`E` (off to max).
