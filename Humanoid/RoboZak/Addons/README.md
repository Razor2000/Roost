# The RoboZak's add-ons

Its own parts, one add-on each (the format: [`../../../Software/addons.py`](../../../Software/addons.py)),
found in the maintainer's photos of it opened up ([`../Media/`](../Media/README.md), 2026-12-01) and
placed on the ports its CDs' programs use ([`../Third-Party/README.md`](../Third-Party/README.md)).
Every weight and current is an estimate until weighed and measured; every port is to confirm with the
probe.

| Folder | Add-on | Port | On Stock | Seen in |
|---|---|---|---|---|
| [`Gyro/`](Gyro/addon.json) | Hitec HG-R01 gyro (one axis), on a shoulder (the right, from photo 120), steadying the ankle rolls | AD0 + AD4 (gyro 1) | Yes | photo 120 |
| [`Accelerometer/`](Accelerometer/addon.json) | Two-axis accelerometer board (two rows of –, +, S pads), its pins bent into the end of the AD header: which way it fell | AD5 + AD6 (AD6 front-back) | Yes | photos 116, 121, 122 |
| [`IR-Proximity-Sensor/`](IR-Proximity-Sensor/addon.json) | Infrared LED and receiver behind the chest's right window: something close in front | AD2 | Yes | photo 119 |
| [`IR-Receiver/`](IR-Receiver/addon.json) | The Remocon's IR sensor, on top of the head | AD7 | Yes | (the maintainer) |
| [`Bluetooth/`](Bluetooth/addon.json) | The RoboNova's Bluetooth module (Promi-ESD), moved over in place of the voice board (2026-12-03): the Control Room's link, at 4800 baud. Its setup: [`../../RoboNova1/Addons/Bluetooth/`](../../RoboNova1/Addons/Bluetooth/README.md) | serial (ETX/ERX) | Yes | |
| [`Voice-Recognition/`](Voice-Recognition/addon.json) | Voice recognition board with its microphone, inside the chest front | serial (ETX/ERX, 9600) | No: swapped out for the Bluetooth module (2026-12-03) | photos 118, 124, 125 |
| [`RF-Receiver/`](RF-Receiver/addon.json) | Hitec HFS-RU01 radio receiver, FM 27 MHz, for the Zebra 4FM transmitter: sends the remote's codes as serial at 9600 baud; beside the head | PWM2 (top-left header, third column) | Yes | photos 114, 117 |
| [`Light-Sensors/`](Light-Sensors/addon.json) | Light-dependent resistors: one in the bottom of each foot (whether it's on the floor), one in the chest | not known (the CDs read the soles on AD1) | No: ports not known | photos 119, 123 |

**In the CDs' programs but not found in the photos:** a touch sensor (AD1), a sound sensor (AD3; it
may be the voice board's microphone) and a light on output 52 (the "chest light" programs). The
first Italian issue also lists a temperature sensor.

**The AD header** (photos 116, 121, 122): only the accelerometer board is plainly on it; most of its
pins look empty in photo 121, and its port numbers can't be read in any photo. So the other sensors'
ports (the gyro, the IR proximity sensor, the Remocon's IR sensor) are still the CDs' programs' and
Hitec's, not seen: the probe confirms them all.

**The firmware** (photo 121): the MR-C3024's chip is labelled **v2.5 07.04**, but that's only the
chip's label from the factory (the RoboNova's says "V2.5 08.04" and runs 2.7x). The RoboZak's CDs
carry roboBASIC v2.72, so its firmware is probably 2.7x too, reflashed when newer: roboBASIC shows it
when it connects. Never reflash it (Decision 0004, as for the RoboNova).

**The black box with a round window above the chest** (photo 119) isn't the IR sensor (that's on the
head): what it is, and where it plugs in, isn't known yet.

**The radio receiver** (Robot Store (HK)'s listing, read 2026-12-01): Hitec's HFS-RU01 turns the Zebra 4FM
transmitter's stick moves into RoboNova remote codes, sent as serial at 9600 baud on one wire; Hitec
made it to plug into the ETX port or the radio port. 10 g, 4.8-6.0 V, under 25 mA. Turn the
transmitter on with the sticks centred before powering the robot. Sold in Japan in 2009 as a set with the
Zebra 4FM (13,800 yen; crystals extra), or alone (4,800 yen) (Robot Watch, 2009-02-16).
