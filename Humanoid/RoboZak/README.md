# RoboZak

**New here?** This is one of [Roost](../../README.md)'s robots. [Open it on the hosted copy](https://razor2000.github.io/Roost/Software/Control-Room/#robot/Humanoid/RoboZak) (nothing to install) to see its variants, stages and moves and drive its simulation; where it has got to is in the [robot table](../../README.md#the-robots); how robots, variants, add-ons and stages fit together, and how to work on it with the real robot, is in [the guide](../../Product/Guide.md).

A humanoid, made by [`Software/addrobot.py`](../../Software/addrobot.py) from the humanoid demo robot ([`../../Humanoid/Example-Humanoid-18/`](../../Humanoid/Example-Humanoid-18/README.md)), proposal [0049](../../Development/Proposals/0049-a-new-robot-drawn-from-its-kind.md). Its numbers are the demo robot's, scaled to its size: guesses until the stages measure them.

Controller: Hitec's **MR-C3024**, as on the RoboNova-1, programmed in roboBASIC.

**What's known so far** (from the maintainer, and the Italian partwork's first issue, 2007, in
`Third-Party/`): Hitec's RoboZak, the RoboNova-1's successor, sold in weekly parts, with the
RoboNova's **HSR-8498HB servos**, **20** of them (the maintainer, 2026-12-01; the partwork's
first issue says 18). Each leg has **6 servos** with **swivel hips** (as the 18-servo
example it's made from: hip yaw on ch 5 and 23), and each arm **4**: shoulder pitch, shoulder roll,
elbow and a **pincer** at its end (its own, not the RoboNova's gripper). From the CDs' programs
([`Third-Party/README.md`](Third-Party/README.md)): the pincers on **ch 9** (left) and **ch 15** (right), and its
shoulder rolls stand at 30 with the arms down, as the RoboNova's (its joint map says so). Its
`standard_pose` is the basic move library's (`basic_moves.py` designs it from the drawing, and
`check_all.py` keeps the two the same); the CDs' own is
`100,76,145,93,100,100,100,30,80,77,100,100,100,30,80,77,100,100,100,76,145,93,100,94`: the same to
within a degree or two, except the elbows (80, bent in to the hips) and the pincers (77). All to
confirm on the robot (the probe, Calibrate). Proposal
[0102](../../Development/Proposals/0102-a-robots-own-standing-pose.md) (Discussing) would let it stand in the CDs' pose. Programmed from the PC or driven by its remote. Still to
find out at Bring-up: its size, weight and battery.

**Its sensors** (from photos of it opened up, 2026-12-01, and the CDs' programs: [`Addons/`](Addons/README.md)):
a gyro, an accelerometer, an infrared proximity sensor in the chest, the Remocon's IR sensor, the
RoboNova's Bluetooth module (on ETX/ERX, in place of its voice board since 2026-12-03: the Control Room's link) and a radio receiver (on PWM2) are on its Stock variant; light sensors (in both soles and the chest) are
found but not yet placed. Its controller's chip is labelled v2.5, a factory label: its firmware is probably 2.7x.

| File | Its job | Written by |
|---|---|---|
| [`robot.json`](robot.json) | The front door: what it is, and where its files are (`"paths"`; [`../../Software/robots.py`](../../Software/robots.py)) | typed |
| [`robozak.json`](robozak.json) | Its profile: size, moves and command letters, for the mapper (`../../Software/Mapping/rnmap/profile.py`); scaled from the demo robot's, guesses | typed, or saved (✎ Robot) |
| [`wiring.json`](wiring.json) | Which channel and AD port each part is on, for the probe: the drawing's | made from its drawing by Software/body.py --wiring (✎ Robot and the probe save into the drawing) |
| [`body.json`](body.json) | Its body diagram (`../../Software/body.py`, proposal 0049): each part, what it hangs from, how it turns and how far; narrow ranges, every value a guess | typed (later saved: the Add a robot page) |
| [`Variants/Stock/variant.json`](Variants/Stock/variant.json) | Its variants, a folder each (stock only to start, Decision 0040) and their notes on the shared stages | typed, or saved (✎ Robot, Stages) |
| [`Programs/`](Programs/README.md) | What's downloaded onto it, per variant: `Get-It-Working.bas` for Stock (stages 2 to 4 over the Bluetooth link) | generated (`Software/roboBasic/regenerate_all.py`) |
| [`Media/`](Media/README.md) | Its photos: opened up, 2026-12-01 (published without their location data) | the maintainer's |
| [`Addons/`](Addons/README.md) | Its own parts, one add-on each: the gyro, accelerometer, IR proximity sensor, the Remocon's IR sensor and the voice board on Stock; the radio receiver and light sensors not yet placed | typed |
| [`Proposals/`](Proposals/README.md) | Its own planned work | typed |

Status: every stage not started (the project page lists them); nothing here is robot-tested.
