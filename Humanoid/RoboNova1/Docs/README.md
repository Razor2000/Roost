# Reference documents

Downloaded 2026-11-08. The full manuals are on the CDs (`..\Third-Party\Install\CD1\`, `..\Third-Party\Install\CD2\manuals\`).

| File | What it is | Source |
|---|---|---|
| `../Third-Party/Docs/MR-C3024-Controller-Spec-English-v1.pdf` | Controller specification (4 pages) | davidbuckley.net |
| `../Third-Party/Docs/HSR-8498HB-General-Specification-050623.pdf` | Hitec's servo specification, June 2005 (11 pages) | davidbuckley.net |
| `../Third-Party/Docs/HSR-8498HB-Servo-iBot.pdf` | i-Bot's servo notes (10 pages) | robosavvy.co.uk |
| `../Third-Party/Docs/about_v272.pdf` | What roboBASIC v2.72 changes (see the warning below) | GitHub archive `02_robobasic_v2.72` |
| `..\Third-Party\Docs\mech-puppeteer\` | Notes and readme for MECH Puppeteer, Matt Bauer's Bluetooth/remote control tool. The program itself was not downloaded. | GitHub archive `10_mech-puppeter` |
| `..\Third-Party\Docs\Images\` | Controller connector map and 2008 pinout, serial cable wiring, I2C wiring, remote key map, servo numbering, SP03 photo | GitHub archive `04_images` |

## Serial programming cable (`..\Third-Party\Docs\Images\serial-cable-configuration.jpg`)

A 3-pole jack plug to a DB9 socket (female):

| DB9 pin | Signal | Jack |
|---|---|---|
| 3 | TxD | tip |
| 2 | RxD | ring |
| 5 | GND | sleeve |

That's enough to make a replacement cable. The diagram doesn't give the jack size. A RoboSavvy
user says it's 2.5 mm; measure yours.

## roboBASIC v2.72: read before upgrading

The first time v2.72 uploads a program, it **offers to upgrade the MR-C3024's firmware**. The new
firmware adds flash storage and a new "MR-C3024F" controller type. Forum advice is to stay on
v2.5 (on your CD2) until the robot and serial link are proven working. The archive also holds
i-Bot's rescue firmware and the RoboFlash tool, for a robot locked up by a bad program in flash.
Those weren't downloaded: they're unofficial programs and firmware.

## HMI servo protocol (summary of RoboSavvy's HMI_Info page)

Direct serial commands to HSR-8498HB servos, up to 127 servos by ID. Every packet is 7 bytes:
`0x80, command, data1, data2, checksum (sum of the first four), 0x00, 0x00`.
The servo replies with 2 bytes.

| Command | Byte | Does |
|---|---|---|
| B_Version | 0xE7 | Read firmware version and servo ID |
| B_Battery | 0xE8 | Read current and voltage (raw 0-255) |
| B_ID_R_POS_PC | 0xE9 | Read a servo's speed and position |
| B_ID_W_MOV_MAX | (see page) | Set a servo's target position |
| B_motor_go_stop | 0xEB | data2 0x00 = stop, 0x01 = go |

Source: https://robosavvy.co.uk/Builders/limor/HMI_Info.html. One forum post says the link runs
at 19,200 baud, serial TTL. Only needed if you drive the servos without the MR-C3024.

## Also here

- `Previous-Owner-Robot.md`: **what the previous owner fitted to your robot**, their program's
  remote-key map, the custom-firmware question, and where all their files went
- `../Third-Party/Docs/HSR-8498HB-sheet.pdf`: a short servo data sheet
- `../Third-Party/Docs/RoboNova-1-brochure.pdf`: Hitec/Multiplex sales brochure
