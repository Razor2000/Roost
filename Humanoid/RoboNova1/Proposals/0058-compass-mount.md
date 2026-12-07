# 0058: A compass mount, away from the servos: on top of the head, or a mast behind it

| | |
|---|---|
| **Status** | In progress (Accepted 2026-11-27) |
| **Opened** | 2026-11-25 |
| **Robots** | Humanoid/RoboNova1 |
| **Area** | The robot's add-ons and its 3D models; mapping (the heading line) (`../../../Product/Features.md`) |
| **Issue** | (none yet) |

## The problem

The compass (proposal 0018: a CMPS14 on the stock controller, or a BNO085 with the ESP32 head) is
magnetic, and every servo has a motor magnet. Its README says to mount it as far from the servos
as possible (`../Addons/Compass-CMPS03/`), but there's no place for it yet. The middle of the
chest is going to the head-pan servo, and the shoulders, where the gyros go (0057), sit right on
the shoulder servos: the worst place for a compass.

## The idea

A small printed holder in one of two places, picked once the room is measured:

- **A: on top of the head.** The furthest point from the servos, about 40 mm above the head-pan
  servo and further from the rest. It turns with the head, so the program subtracts the pan
  angle, which it already knows (`Mapping-Robot.bas`'s pan position), before using the heading.
  The holder is a cap screwed or clipped to the head's top, with the board flat and level.
- **B: a mast behind the head.** A short printed post on the top frame's back edge, behind the
  head's turning circle (about 25 mm from the centre), with the board on top above head height.
  It's fixed to the body, so no pan correction is needed. It must clear the programming socket
  behind the head and the LCD backpack's top edge.

Both keep the board level (the CMPS14 is tilt-compensated, the CMPS03 is not), its arrow
pointing forward, and its 4-wire I2C lead short (the README's limit for hand-driven I2C).

With a **BNO085** (the ESP32 head, its own variant) the heading can come from its gyro alone, so the
magnets matter much less and it could sit in a shoulder pod (0057) instead. This proposal is
for the magnetic compass on the stock controller.

## Why it's worth it

A heading makes the dead-reckoned map hold its shape on turns (the heading line, `H`, in
`Mapping-Robot.bas`; stage 12, `../../../Software/stages.json`). Put next to a servo, the
compass reads the motor instead of north and the map gets worse, not better.

## What it would change

- **The robot's folder only:** `../3D-Models/Compass-Mount/` (design, STLs, renders, README);
  its weight in the compass add-on's `addon.json` (a few grams); the mount's place in `../Addons/Compass-CMPS03/`.
- **For A:** `Mapping-Robot.template.bas` subtracts the pan angle from the heading (then
  regenerate, `Software/roboBasic/regenerate_all.py`); PC-tested with the probe's simulated
  readings.
- **Safety:** nothing moving of its own. A mast (B) must not catch the arms in a fall.

## How we'd know it works

- PC-tested: the design renders; for A, the pan correction's test (a turned head gives the same
  heading).
- Robot-tested (the maintainer's): with the servos powered and holding, turn the robot through
  a full circle on the floor and log the heading against a phone compass. Then the same with
  the servos moving (a walk on the spot) to see how much they pull it. Compare A and B if both
  are printed.

## Other ways

- **In the chest or on a shoulder:** too close to the servos.
- **On the LCD backpack:** close to the controller and the back's servos; worth a reading if
  A and B can't be made to work.
- **Gyro heading only (BNO085):** best in the end, but it needs the ESP32 head; see 0018.

## The work

Accepted by the maintainer on 2026-11-27. The same day, after the first designs, the maintainer
chose **B, fixed to the body, as a bridge on the back cover's two top screws** (below), and
dropped A: the head's top isn't flat, so a cap would need the head modelled first.

- [x] **Design the bridge** (needs judgement, done 2026-11-27): `../3D-Models/Compass-Mount/`
  (OpenSCAD, the STL, pictures, README). It stands on the back cover's top, held by the cover's
  own PH/T 2×26 mm screws through counterbored feet, with a beam above the head and the
  compass in the middle. Every size the robot sets is a parameter, as it hasn't been measured.
- [ ] **Measure and print it** (the maintainer's): the README's "Before printing: measure".
- [ ] **Test it on the robot** (the maintainer's): the full circle and the walk on the spot
  (How we'd know it works), and say here how it read.

## Open questions

- How far is far enough? A test with a servo moved toward the board on the bench would say.

## Discussion

- 2026-11-25, Claude: written at the maintainer's request, with 0057 (the shoulder pods), after
  the head pan takes the middle of the chest.
- 2026-11-27, the maintainer: accepted, design both. The CMPS14 is here (its wiring:
  `../Addons/Compass-CMPS03/wiring.svg`).
- 2026-11-27, the maintainer: the head isn't flat, so drop A; B is better, fixed to the top
  plate. The plate's back corner screws are under the back cover's raised corners, where the
  cover's own two top screws go (manual p.37 and p.49), so the mount screws into the back
  cover with those. Claude redesigned B as a bridge over the back of the head.
